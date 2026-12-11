#pragma once
// Copy to config.local.h. Standalone uses one board and USB; no peer MAC needed.
// RAW ESP32 GPIOs: official YoloUNO pinout maps SDA=11, SCL=12, D3=GPIO6.
// Confirm the actual board/module before connecting its power supply.
#define I2C_SDA_PIN 11
#define I2C_SCL_PIN 12
#define FAN_PIN 6
#define FAN_ACTIVE_HIGH 1
// Optional LCD1602 on a RED I2C port (I2C2), sharing SDA/SCL with DHT20.
// 0x21 is the OhStem LCD address; standalone also checks 0x27 and 0x3F.
#define LCD_ENABLED 1
#define LCD_I2C_ADDRESS 0x21
#define RADIO_CHANNEL 1
#define SAMPLE_MS 2000
#define FAN_LEASE_MS 30000
#define ROOM_DEVICE "room-node-01"
// Optional legacy ESP-NOW roles only; ignored by the standalone firmware.
// Each board's PEER_MAC must be the OTHER board's Wi-Fi STA MAC printed at boot.
static const uint8_t PEER_MAC[6] = {0x02, 0, 0, 0, 0, 1};
// Set a different 16-byte random key on BOTH boards before a real demo.
static const uint8_t RADIO_KEY[16] = {'R','E','P','L','A','C','E','_','T','H','I','S','_','K','E','Y'};
#define LOCAL_AP_SSID "SmartRoom-Node"
#define LOCAL_AP_PASSWORD "ChangeMe2353"
#define LOCAL_USER "admin"
#define LOCAL_PASSWORD "ChangeMe2353"
