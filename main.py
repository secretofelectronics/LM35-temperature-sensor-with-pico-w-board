import network
import socket
from machine import ADC, Pin
import time

# ================= LM35 SETUP =================
lm35 = ADC(26)   # GP26 = ADC0

def read_temperature():
    adc_value = lm35.read_u16()
    voltage = adc_value * 3.3 / 65535
    temperature = voltage * 100   # LM35: 10mV per °C
    return round(temperature, 2)

# ================= AP MODE SETUP =================
ap = network.WLAN(network.AP_IF)
ap.config(essid="PICO-LM35", password="12345678")
ap.active(True)

while not ap.active():
    pass

print("Access Point Active")
print("IP:", ap.ifconfig()[0])

# ================= HTML PAGE =================
html = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>LM35 Temperature Monitor</title>
<style>
body {
    background: linear-gradient(135deg, #1d2671, #c33764);
    font-family: Arial, sans-serif;
    text-align: center;
    color: white;
}
.card {
    margin: 80px auto;
    width: 300px;
    padding: 30px;
    background: rgba(255,255,255,0.15);
    border-radius: 15px;
    box-shadow: 0 10px 25px rgba(0,0,0,0.3);
}
.temp {
    font-size: 48px;
    font-weight: bold;
}
.unit {
    font-size: 22px;
}
.footer {
    margin-top: 20px;
    font-size: 14px;
    opacity: 0.8;
}
</style>
</head>
<body>

<div class="card">
    <h2>🌡️ LM35 Temperature</h2>
    <div class="temp" id="temp">--</div>
    <div class="unit">°C</div>
    <div class="footer">Live | Pico W AP Mode</div>
</div>

<script>
function updateTemp() {
    fetch("/temp")
    .then(response => response.text())
    .then(data => {
        document.getElementById("temp").innerHTML = data;
    });
}
setInterval(updateTemp, 1000);
updateTemp();
</script>

</body>
</html>
"""

# ================= WEB SERVER =================
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

print("Web server running...")

while True:
    conn, addr = server.accept()
    request = conn.recv(1024).decode()

    if "/temp" in request:
        temp = read_temperature()
        conn.send("HTTP/1.1 200 OK\nContent-Type: text/plain\n\n")
        conn.send(str(temp))
    else:
        conn.send("HTTP/1.1 200 OK\nContent-Type: text/html\n\n")
        conn.send(html)

    conn.close()
