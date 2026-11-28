#include <Arduino.h>
 
constexpr int RFID_RX = 16;
constexpr int RFID_TX = 17;
constexpr size_t ID_LENGTH = 10;
constexpr size_t FRAME_LENGTH = 12;  // 10 znaków ID + 2 znaki sumy kontrolnej
 
char frame[FRAME_LENGTH];
size_t length = 0;
bool receiving = false;
 
int hexValue(int character) {
  if (character >= '0' && character <= '9') return character - '0';
  if (character >= 'A' && character <= 'F') return character - 'A' + 10;
  if (character >= 'a' && character <= 'f') return character - 'a' + 10;
  return -1;
}
 
int byteFromHex(size_t index) {
  return (hexValue(frame[index]) << 4) | hexValue(frame[index + 1]);
}
 
void printTag() {
  int checksum = 0;
  for (size_t i = 0; i < ID_LENGTH; i += 2) {
    checksum ^= byteFromHex(i);
  }
 
  if (checksum != byteFromHex(ID_LENGTH)) {
    Serial.println("Blad sumy kontrolnej RFID");
    return;
  }
 
  Serial.print("ID taga: ");
  Serial.write(reinterpret_cast<const uint8_t *>(frame), ID_LENGTH);
  Serial.println();
}
 
void setup() {
  Serial.begin(115200);
  Serial2.begin(9600, SERIAL_8N1, RFID_RX, RFID_TX);
  Serial.println("Grove RFID 125 kHz. Zbliz tag do cewki.");
}
 
void loop() {
  while (Serial2.available() > 0) {
    const int data = Serial2.read();
 
    if (data == 0x02) {
      length = 0;
      receiving = true;
    } else if (receiving && data == 0x03) {
      if (length == FRAME_LENGTH) printTag();
      receiving = false;
    } else if (receiving) {
      if (length < FRAME_LENGTH && hexValue(data) >= 0) {
        frame[length++] = static_cast<char>(data);
      } else {
        receiving = false;
      }
    }
  }
}