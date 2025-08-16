from flask import Flask, request, jsonify
import math

app = Flask(__name__)

@app.route('/process', methods=['POST'])
def process_data():
    data = request.json
    vehicle_count = data['vehicle_count']
    green_signal_time = calculate_green_signal_time(vehicle_count)
    return jsonify({'green_signal_time': green_signal_time})

def calculate_green_signal_time(vehicle_count):
    gst = vehicle_count * 2.5  # Example calculation
    return min(math.ceil(gst), 30)  # Round up to nearest integer and limit to 30 sec

if __name__ == '__main__':
    app.run(debug=True)