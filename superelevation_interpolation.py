# Superelevation Interpolation from Green Book Table

import csv
import sys

def load_table_from_csv(csv_path):
    table_data = {}
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        speeds = [int(col[1:]) for col in reader.fieldnames if col.startswith('V')]
        for row in reader:
            e = float(row['e'])
            for speed in speeds:
                if speed not in table_data:
                    table_data[speed] = {'max_e': 8.0, 'data': []}  # Assuming max 8.0
                r = int(row[f'V{speed}'])
                table_data[speed]['data'].append((e, r))
    # Sort data by e ascending (since higher e, lower r)
    for speed in table_data:
        table_data[speed]['data'].sort(key=lambda x: x[0])
    return table_data

# Load the table
green_book_table = load_table_from_csv('green_book_table.csv')

def find_design_superelevation(target_R, design_speed, table_data):
    """
    Find the design superelevation (ed) by interpolating for the given radius and design speed.

    :param target_R: Target radius in feet
    :param design_speed: Design speed in mph
    :param table_data: Dict of table data
    :return: Design superelevation in %, or None if out of range
    """
    if design_speed not in table_data:
        raise ValueError(f"Design speed {design_speed} not in table data")

    speed_data = table_data[design_speed]['data']
    e_values = [e for e, r in speed_data]
    r_values = [r for e, r in speed_data]

    # Sort r_values descending if not already
    if r_values != sorted(r_values, reverse=True):
        # Sort both lists by r descending
        combined = sorted(zip(e_values, r_values), key=lambda x: x[1], reverse=True)
        e_values, r_values = zip(*combined)
        e_values = list(e_values)
        r_values = list(r_values)

    if target_R >= r_values[0]:  # Larger than max R, use min e
        return round(e_values[0], 2)
    elif target_R <= r_values[-1]:  # Smaller than min R, use max e
        return round(e_values[-1], 2)
    else:
        # Interpolate
        for i in range(len(r_values) - 1):
            if r_values[i] >= target_R >= r_values[i+1]:
                R1, R2 = r_values[i], r_values[i+1]
                e1, e2 = e_values[i], e_values[i+1]
                ed = e1 + (target_R - R1) * (e2 - e1) / (R2 - R1)
                return round(ed, 2)

    return None  # Should not reach here

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 superelevation_interpolation.py <radius> <speed>")
        print("Example: python3 superelevation_interpolation.py 623.82 50")
        sys.exit(1)
    try:
        radius = float(sys.argv[1])
        speed = int(sys.argv[2])

        result = find_design_superelevation(radius, speed, green_book_table)
        if result is not None:
            print(f"The design superelevation (ed) for R={radius} at {speed} mph is: {result}%")
        else:
            print("Radius out of table range")
    except ValueError:
        print("Invalid input. Please enter numeric values for radius and speed.")