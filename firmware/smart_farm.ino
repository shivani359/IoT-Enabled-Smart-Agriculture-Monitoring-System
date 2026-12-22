#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>

const char* SSID = "Your_SSID";
const char* PASS = "Your_Password";
const char* BROKER = "broker.hivemq.com";        // public: test data only
const char* TOPIC = "farm/change-me-123/data";   // make this unique

const int SOIL = 34, LDR = 35, DHTPIN = 4, RELAY = 25;
const int DRY = 3200, WET = 1300;                // calibrate with your sensor
const int ON_BELOW = 35, OFF_ABOVE = 60;

DHT dht(DHTPIN, DHT22);
WiFiClient net;
PubSubClient mqtt(net);
bool pump = false;
unsigned long last = 0;

void setup() {
  Serial.begin(115200);
  digitalWrite(RELAY, HIGH);                     // active-LOW relay: HIGH = off
  pinMode(RELAY, OUTPUT);
  dht.begin();
  WiFi.begin(SSID, PASS);
  mqtt.setServer(BROKER, 1883);
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    if (!mqtt.connected()) mqtt.connect(("farm-" + String((uint32_t)ESP.getEfuseMac())).c_str());
    mqtt.loop();
  }
  if (millis() - last < 5000) return;
  last = millis();

  int soil = constrain(map(analogRead(SOIL), DRY, WET, 0, 100), 0, 100);
  if (soil < ON_BELOW) pump = true;              // irrigation works even offline
  else if (soil > OFF_ABOVE) pump = false;
  digitalWrite(RELAY, pump ? LOW : HIGH);

  float t = dht.readTemperature(), h = dht.readHumidity();
  if (isnan(t) || isnan(h)) { Serial.println("DHT read failed"); return; }

  char msg[160];
  snprintf(msg, sizeof(msg), "{\"temp\":%.1f,\"hum\":%.1f,\"soil\":%d,\"light\":%d,\"pump\":%d}",
           t, h, soil, analogRead(LDR), pump);
  Serial.println(msg);
  if (mqtt.connected()) mqtt.publish(TOPIC, msg);
}
