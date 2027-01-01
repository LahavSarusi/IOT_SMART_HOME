# Test 1: monitor the DHT for 10 min, collect 20 samples (one every 30 sec)
# and create an excel file with temperature and humidity curves.
# Run DHT.py and press Enable/Connect before this script.
import time
from datetime import datetime
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from cubes import Cubes

MONITOR_TIME = 10*60    # sec
SAMPLES = 20
STEP = MONITOR_TIME/SAMPLES


class DhtTest(Cubes):
    def __init__(self):
        Cubes.__init__(self)
        self.samples = []
        self.start_time = time.time()

    def on_dht(self, temperature, humidity):
        # the emulator sends data every 5 sec, we need one sample for every 30 sec
        passed = time.time()-self.start_time
        if len(self.samples) < SAMPLES and passed >= len(self.samples)*STEP:
            self.samples.append((datetime.now().strftime("%H:%M:%S"), temperature, humidity))
            self.log("sample %2d: temperature=%.1f humidity=%.1f"
                     % (len(self.samples), temperature, humidity))


def add_chart(sheet, column, title, units, color, place, last_row):
    chart = LineChart()
    chart.title = title
    chart.x_axis.title = "Time"
    chart.y_axis.title = units
    chart.add_data(Reference(sheet, min_col=column, min_row=1, max_row=last_row), titles_from_data=True)
    chart.set_categories(Reference(sheet, min_col=2, min_row=2, max_row=last_row))
    chart.series[0].graphicalProperties.line.solidFill = color
    chart.series[0].smooth = False
    chart.legend = None
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    chart.y_axis.number_format = '0.0'
    chart.width, chart.height = 20, 8
    sheet.add_chart(chart, place)


def save_excel(samples):
    book = Workbook()
    sheet = book.active
    sheet.title = "DHT"
    sheet.append(["Sample", "Time", "Temperature [C]", "Humidity [%]"])
    for i, (t, temperature, humidity) in enumerate(samples, 1):
        sheet.append([i, t, temperature, humidity])
    for column, width in zip("ABCD", (9, 11, 17, 14)):
        sheet.column_dimensions[column].width = width
    add_chart(sheet, 3, "Temperature", "C", "C00000", "F2", len(samples)+1)
    add_chart(sheet, 4, "Humidity", "%", "1F4E79", "F19", len(samples)+1)
    name = datetime.now().strftime("dht_%Y%m%d_%H%M%S.xlsx")
    book.save(name)
    return name


if __name__ == "__main__":
    test = DhtTest()
    test.start()
    test.start_time = time.time()
    try:
        time.sleep(MONITOR_TIME)
    except KeyboardInterrupt:
        print("Stopped by user")
    test.stop()
    print("Collected", len(test.samples), "samples")
    if test.samples:
        print("Saved to", save_excel(test.samples))
    else:
        print("No data. Is DHT.py running and connected?")
