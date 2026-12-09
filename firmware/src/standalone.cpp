// One YoloUNO: DHT20 + fan output + local web, USB JSONL to the PC gateway.
#include <Arduino.h>
#include <ArduinoJson.h>
#include <DHT20.h>
#include <Preferences.h>
#include <WebServer.h>
#include <WiFi.h>
#include <Wire.h>
#if __has_include("config.local.h")
#include "config.local.h"
#else
#include "config.example.h"
#endif

WebServer web(80);
DHT20 dht;
Preferences preferences;
uint32_t bootId, sequenceNo = 0, lastSample = 0, latestMs = 0;
uint32_t lastCommandId = 0, lastCommandMs = 0;
float temperature = 0, humidity = 0;
bool fan = false, haveLatest = false, sensorOk = false, discardLine = false;
String serialLine;

void outputFan(bool value) {
    fan = value;
    digitalWrite(FAN_PIN, FAN_ACTIVE_HIGH ? value : !value);
}

void acknowledge(uint32_t id) {
    StaticJsonDocument<128> json;
    json["type"] = "ack";
    json["id"] = id;
    json["value"] = fan;
    serializeJson(json, Serial);
    Serial.println();
}

void command(uint32_t id, bool value) {
    if (!id || id < lastCommandId) {
        Serial.println("# Rejected stale command ID; retain gateway DB and node NVS");
        return;
    }
    if (id > lastCommandId) {
        // Persist the id before applying output; do not claim success if NVS fails.
        if (preferences.putUInt("last_id", id) != sizeof(uint32_t)) {
            outputFan(false);
            Serial.println("# Cannot persist command ID; output remains off");
            return;
        }
        lastCommandId = id;
        outputFan(value);
        lastCommandMs = millis();
    }
    // A retried ID reports actual output, without applying it or renewing its lease.
    acknowledge(id);
}

void pollSerial() {
    // Bound work per loop so serial traffic cannot starve sensing/web/lease checks.
    for (int n = 0; Serial.available() && n < 256; ++n) {
        char ch = Serial.read();
        if (ch == '\n') {
            if (!discardLine) {
                StaticJsonDocument<192> json;
                if (!deserializeJson(json, serialLine) && json["type"] == "command" &&
                    json["id"].is<uint32_t>() && json["value"].is<bool>()) {
                    command(json["id"].as<uint32_t>(), json["value"].as<bool>());
                }
            }
            serialLine = "";
            discardLine = false;
        } else if (!discardLine && ch != '\r') {
            if (serialLine.length() < 256) serialLine += ch;
            else { serialLine = ""; discardLine = true; }
        }
    }
}

void sampleSensor() {
    if (millis() - lastSample < SAMPLE_MS) return;
    lastSample = millis();
    int status = dht.read();
    sensorOk = status == DHT20_OK;
    if (sensorOk) {
        temperature = dht.getTemperature();
        humidity = dht.getHumidity();
        sensorOk = isfinite(temperature) && isfinite(humidity) &&
                   temperature >= -40 && temperature <= 85 && humidity >= 0 && humidity <= 100;
    }
    if (!sensorOk) {
        outputFan(false);
        Serial.printf("# DHT20 error=%d; no fabricated telemetry\n", status);
        return;
    }
    haveLatest = true;
    latestMs = millis();
    StaticJsonDocument<320> json;
    json["type"] = "telemetry";
    json["device"] = ROOM_DEVICE;
    json["boot"] = bootId;
    json["seq"] = ++sequenceNo;
    json["temperature"] = temperature;
    json["humidity"] = humidity;
    json["fan"] = fan;
    json["data_source"] = "hardware";
    serializeJson(json, Serial);
    Serial.println();
}

bool authorized() {
    if (web.authenticate(LOCAL_USER, LOCAL_PASSWORD)) return true;
    web.requestAuthentication();
    return false;
}

void beginWeb() {
    web.on("/", HTTP_GET, []() {
        if (!authorized()) return;
        web.send(200, "text/html; charset=utf-8", R"HTML(
<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SmartRoom Node</title><style>body{font:18px sans-serif;max-width:640px;margin:40px auto;padding:20px;background:#eef3ef;color:#163433}button{padding:12px;margin:8px 8px 8px 0}pre{white-space:pre-wrap}</style>
<h1>SmartRoom Node</h1><p>DHT20 + fan control on one YoloUNO. Commands use the running PC gateway.</p>
<pre id="state">Connecting...</pre><button onclick="setFan(true)">Fan On</button><button onclick="setFan(false)">Fan Off</button><p id="result" role="status"></p>
<script>async function refresh(){try{const r=await fetch('/api/state');document.getElementById('state').textContent=JSON.stringify(await r.json(),null,2)}catch(e){document.getElementById('state').textContent='Node disconnected'}}
async function setFan(value){try{const r=await fetch('/api/fan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({value})});document.getElementById('result').textContent=r.ok?'Requested via PC gateway; check confirmed fan state.':'Request failed'}catch(e){document.getElementById('result').textContent='Request failed'}}
setInterval(refresh,1000);refresh()</script></html>)HTML");
    });
    web.on("/api/state", HTTP_GET, []() {
        if (!authorized()) return;
        StaticJsonDocument<320> json;
        json["device"] = ROOM_DEVICE;
        json["mode"] = "standalone";
        json["sensor_ok"] = sensorOk;
        json["connected"] = haveLatest && sensorOk && millis() - latestMs < 15000;
        json["fan"] = fan;
        if (haveLatest) {
            json["temperature"] = temperature;
            json["humidity"] = humidity;
            json["age_ms"] = millis() - latestMs;
            json["seq"] = sequenceNo;
        }
        String body;
        serializeJson(json, body);
        web.send(200, "application/json", body);
    });
    web.on("/api/fan", HTTP_POST, []() {
        if (!authorized()) return;
        StaticJsonDocument<128> body;
        if (deserializeJson(body, web.arg("plain")) || !body["value"].is<bool>()) {
            web.send(400, "text/plain", "Expected boolean value");
            return;
        }
        StaticJsonDocument<128> request;
        request["type"] = "local_command";
        request["value"] = body["value"].as<bool>();
        serializeJson(request, Serial);
        Serial.println();
        web.send(202, "text/plain", "Sent to PC gateway; see fan telemetry for confirmation");
    });
    web.begin();
}

void setup() {
    // Set the inactive electrical level before enabling the output pin.
    digitalWrite(FAN_PIN, FAN_ACTIVE_HIGH ? LOW : HIGH);
    pinMode(FAN_PIN, OUTPUT);
    outputFan(false);
    Serial.begin(115200);
    delay(800);
    serialLine.reserve(256);
    bootId = esp_random();
    if (!preferences.begin("smartroom", false)) {
        Serial.println("# NVS unavailable; stopped with fan off");
        while (true) delay(100);
    }
    lastCommandId = preferences.getUInt("last_id", 0);
    Wire.begin(I2C_SDA_PIN, I2C_SCL_PIN);
    dht.begin();
    WiFi.mode(WIFI_AP);
    if (!WiFi.softAP(LOCAL_AP_SSID, LOCAL_AP_PASSWORD)) {
        Serial.println("# Local AP unavailable; USB sensing/control remains active");
    }
    beginWeb();
    Serial.printf("# SmartRoom mode=standalone USB JSONL device=%s AP=%s IP=%s\n",
                  ROOM_DEVICE, LOCAL_AP_SSID, WiFi.softAPIP().toString().c_str());
}

void loop() {
    pollSerial();
    web.handleClient();
    if (fan && millis() - lastCommandMs >= FAN_LEASE_MS) outputFan(false);
    sampleSensor();
    delay(1);
}
