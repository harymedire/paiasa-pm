"""Single source of truth for the STEVAL-VL53L9 (PCB4600 Rev A) reconstruction.

Electrical content transcribed from ST schematic pack "STEVAL-VL53L9 schematic
diagrams" Rev 1 and BOM Rev 2. Placement (front-view mm, origin top-left of the
30 x 30 mm outline) estimated from the photographs in data brief DB5805 Rev 2.
"""
PROJECT = "steval-vl53l9"
LIB = "steval_vl53l9"
BOARD_W = 30.0
BOARD_H = 30.0

# ---- part types -------------------------------------------------------------
# footprint names refer to the project library steval_vl53l9.pretty
R0402 = "R_0402_1005Metric"
C0402 = "C_0402_1005Metric"

def R(val, mpn, mfr, desc): return dict(sym="R", value=val, fp=R0402, mpn=mpn, mfr=mfr, desc=desc)
def C(val, mpn, mfr, desc): return dict(sym="C", value=val, fp=C0402, mpn=mpn, mfr=mfr, desc=desc)

R0   = R("0R",   "RC0402JR-070RL", "Yageo", "RES, 0R, Jumper, 1/16W, 0402")
R2K2 = R("2.2k", "RC0402FR-072K2L", "Yageo", "RES, 2.2k, 1%, 1/16W, 0402")
R47K = R("47k",  "ERJ2RKF4702X", "Panasonic", "RES, 47k, 1%, 1/10W, 0402")
C1U   = C("1uF/35V",   "GRM155R6YA105KE11D", "Murata", "CAP, CER, 1uF, 35V, X5R, 0402")
C4U7  = C("4.7uF/6.3V","C1005X5R0J475K050BC", "TDK", "CAP, CER, 4.7uF, 6.3V, X5R, 0402")
C10N  = C("10nF/25V",  "04023D103KAT2A", "AVX", "CAP, CER, 10nF, 25V, X5R, 0402")
C10U  = C("10uF/6.3V", "GRJ155R60J106ME11D", "Murata", "CAP, CER, 10uF, 6.3V, X5R, 0402")
C100N = C("100nF/50V", "GRT155R71H104KE01D", "Murata", "CAP, CER, 100nF, 10%, 50V, X7R, 0402")

def LDO(val):
    return dict(sym="LDK130", value=val, fp="SOT-23-5", mpn=val, mfr="STMicroelectronics",
                desc="IC, REG, LDO, %sV, 0.3A, SOT23-5" % {"LDK130M12R": "1.2", "LDK130M18R": "1.8", "LDK130M28R": "2.8"}[val])

LS = dict(sym="PI4ULS3V204", value="PI4ULS3V204", fp="Diodes_TQFN-14_ZB_3.5x3.5mm_P0.5mm",
          mpn="PI4ULS3V204ZBEX", mfr="Diodes Incorporated",
          desc="IC, 4-Bit Bi-directional Level Shifter, TQFN3.5x3.5-14")
TP = dict(sym="TP", value="TP", fp="TestPoint_Pad_D1.0mm", mpn="", mfr="", desc="Test point, bare copper pad", bom=False)

GND_U3 = ["A1", "A4", "A7", "C1", "E1", "E2", "E4", "E9", "E10", "A2", "A3",
          "B4", "B5", "B6", "B7", "B8", "B9", "D4", "D5", "D6", "D7", "D8", "D9"]

# ---- components: ref -> (part, {pin: net}, dnp) -----------------------------
NC = None  # explicit no-connect
COMP = {}
def add(ref, part, pins, dnp=False):
    COMP[ref] = dict(part, ref=ref, pins=pins, dnp=dnp)

# J1.5/J1.6 are MIPI_D1_N/P on the ST flex-connector sheet; those ports are left open on the top-level sheet.
add("J1", dict(sym="FPC22", value="FH12A-22S-0.5SH(55)", fp="Hirose_FH12-22S-0.5SH_1x22-1MP_P0.50mm_Horizontal",
               mpn="FH12A-22S-0.5SH(55)", mfr="Hirose", desc="Connector FFC and FPC 0.5MM 22 POS top contact"),
    {"1": "GND", "2": "MIPI_D0_N", "3": "MIPI_D0_P", "4": "GND", "5": NC, "6": NC, "7": "GND",
     "8": "MIPI_CLK_N", "9": "MIPI_CLK_P", "10": "GND", "11": "HOST_SYNC_IN", "12": "HOST_INTR", "13": "GND",
     "14": NC, "15": NC, "16": "GND", "17": "HOST_XSHUT", "18": "HOST_AP_CLK", "19": "GND",
     "20": "HOST_SCL", "21": "HOST_SDA", "22": "P3V3", "23": NC, "24": NC})  # shell pins 23/24 drawn as open stubs
add("J2", dict(sym="HDR8", value="M20-9990845", fp="PinHeader_1x08_P2.54mm_Vertical", mpn="M20-9990845", mfr="Harwin",
               desc="CONN, HEADER, 08 POS, 8x1, 2.54mm, T/H, VERT"),
    {"1": "GND", "2": "HOST_SDA", "3": "HOST_SCL", "4": "HOST_AP_CLK", "5": "HOST_XSHUT", "6": "HOST_INTR",
     "7": "HOST_SYNC_IN", "8": "P3V3"})
add("J3", dict(sym="HDR3", value="M50-3530342", fp="PinHeader_1x03_P1.27mm_Vertical", mpn="M50-3530342", mfr="Harwin",
               desc="CONN, HEADER, 3POS, 1.27MM, T/H, MALE (fit jumper M50-1900005 on 1-2)"),
    {"1": "P3V3", "2": "HOST_IOVDD", "3": "P1V8"})

for ref, val, out, byp, cin, cout, cbyp in (("U5", "LDK130M28R", "P2V8", "BYP_2V8", "C12", "C13", "C14"),
                                            ("U6", "LDK130M18R", "P1V8", "BYP_1V8", "C15", "C17", "C19"),
                                            ("U7", "LDK130M12R", "P1V2", "BYP_1V2", "C16", "C18", "C20")):
    add(ref, LDO(val), {"1": "P3V3", "2": "GND", "3": "PWR_EN", "4": byp, "5": out})
    add(cin, C1U, {"1": "P3V3", "2": "GND"})
    add(cout, C10U, {"1": out, "2": "GND"})
    add(cbyp, C10N, {"1": byp, "2": "GND"})
add("R20", R47K, {"1": "P3V3", "2": "PWR_EN"})

add("U1", LS, {"1": "HOST_IOVDD", "2": "HOST_SDA", "3": "HOST_SCL", "4": "HOST_SYNC_IN", "5": "HOST_XSHUT", "6": NC,
               "7": "GND", "8": "LS_ENABLE", "9": NC, "10": "SENSOR_XSHUT", "11": "SENSOR_SYNC_IN",
               "12": "SENSOR_SCL", "13": "SENSOR_SDA", "14": "P1V8", "15": NC})
add("U2", LS, {"1": "HOST_IOVDD", "2": "HOST_AP_CLK", "3": "HOST_INTR", "4": NC, "5": NC, "6": NC,
               "7": "GND", "8": "LS_ENABLE", "9": NC, "10": NC, "11": NC,
               "12": "SENSOR_INTR", "13": "SENSOR_AP_CLK", "14": "P1V8", "15": NC})
add("R7", R2K2, {"1": "HOST_IOVDD", "2": "HOST_SDA"})
add("R8", R2K2, {"1": "HOST_IOVDD", "2": "HOST_SCL"})
add("R9", R47K, {"1": "HOST_IOVDD", "2": "LS_ENABLE"})
add("C2", C100N, {"1": "HOST_IOVDD", "2": "GND"})
add("C3", C100N, {"1": "P1V8", "2": "GND"})
add("C4", C100N, {"1": "HOST_IOVDD", "2": "GND"})
add("C5", C100N, {"1": "P1V8", "2": "GND"})
add("C1", C100N, {"1": "P3V3", "2": "GND"})
for i, net in enumerate(["SENSOR_SDA", "SENSOR_SCL", "SENSOR_SYNC_IN", "SENSOR_XSHUT", "SENSOR_AP_CLK", "SENSOR_INTR"]):
    add("TP%d" % (i + 1), TP, {"1": net})

u3 = {"A5": "MIPI_D0_P", "A6": "MIPI_D0_N", "A8": "MIPI_CLK_P", "A9": "MIPI_CLK_N", "A10": "SENSOR_INTR",
      "A11": "SENSOR_SCL", "A12": "SENSOR_SDA", "B1": "P3V3", "B12": "SENSOR_XSHUT", "C12": "P1V2", "D1": "P3V3",
      "D12": "SENSOR_SYNC_IN", "E3": NC, "E5": NC, "E6": "P2V8", "E7": "P2V8", "E8": "P1V8", "E11": "AP_CLK_IN",
      "E12": NC}
u3.update({p: "GND" for p in GND_U3})
add("U3", dict(sym="VL53L9CX", value="VL53L9CXV0VE/1", fp="ST_VL53L9CX_LGA-42_12.6x5.9mm", mpn="VL53L9CXV0VE/1",
               mfr="STMicroelectronics", desc="VL53L9 ToF Module, optical LGA 12.1x5.1x4.5mm"), u3)
add("C6", C10U, {"1": "P3V3", "2": "GND"})
add("C7", C10U, {"1": "P3V3", "2": "GND"})
add("C8", C4U7, {"1": "P2V8", "2": "GND"})
add("C9", C1U, {"1": "P1V8", "2": "GND"})
add("C10", C4U7, {"1": "P1V2", "2": "GND"})
add("R17", R2K2, {"1": "P1V8", "2": "SENSOR_SDA"}, dnp=True)
add("R18", R2K2, {"1": "P1V8", "2": "SENSOR_SCL"}, dnp=True)
add("R23", R0, {"1": "SENSOR_AP_CLK", "2": "AP_CLK_IN"})
add("R24", R0, {"1": "OSC_CLK", "2": "AP_CLK_IN"})
add("R25", R0, {"1": "OSC_OE", "2": "GND"})
add("Y1", dict(sym="OSC4", value="12MHz 50ppm", fp="Oscillator_SMD_ECS_2520MV-xxx-xx-4Pin_2.5x2.0mm",
               mpn="ECS-2520MVLC-120-CN-TR", mfr="ECS Inc.", desc="XTAL OSC XO 12MHZ CMOS SMD"),
    {"1": "OSC_OE", "2": "GND", "3": "OSC_CLK", "4": "P1V8"})
add("C21", C100N, {"1": "P1V8", "2": "GND"})

add("U4", dict(sym="M24C64_WLCSP8", value="M24C64-DFCT6TP/K", fp="ST_WLCSP-8_M24C64_CT_1.073x0.959mm",
               mpn="M24C64-DFCT6TP/K", mfr="STMicroelectronics", desc="IC EEPROM 64KBIT I2C 1MHZ 8WLCSP"),
    {"A1": "EE_WC", "A3": "P1V8", "A5": "EE_E1", "B2": "SENSOR_SDA", "B4": "EE_E0", "C1": "SENSOR_SCL",
     "C3": "GND", "C5": "EE_E2"})
add("C11", C100N, {"1": "P1V8", "2": "GND"})
add("R1", R47K, {"1": "P1V8", "2": "EE_WC"}, dnp=True)
add("R2", R47K, {"1": "P1V8", "2": "EE_E0"})
add("R3", R47K, {"1": "P1V8", "2": "EE_E1"}, dnp=True)
add("R4", R47K, {"1": "P1V8", "2": "EE_E2"})
add("R5", R47K, {"1": "EE_E0", "2": "GND"}, dnp=True)
add("R6", R47K, {"1": "EE_E1", "2": "GND"})
add("R10", R47K, {"1": "EE_E2", "2": "GND"}, dnp=True)

MH = dict(sym="MH", value="MountingHole_M2", fp="MountingHole_2.2mm_M2_Pad_D3.6mm", mpn="", mfr="",
          desc="Mounting hole, plated, isolated", bom=False)
for r in ("MP2", "MP3", "MP4", "MP5"):
    add(r, MH, {"1": NC})

# ---- placement: ref -> (x, y, side, hint) -----------------------------------
# hint: "h"/"v" = long axis along X / Y in the front view, or dict pad->(x,y) target
PLACE = {
    "U3": (15.0, 15.0, "F", {"A1": (20.55, 17.39)}),
    "J2": (6.11, 5.10, "B", {"1": (6.11, 5.10), "8": (23.89, 5.10)}),
    "J3": (28.30, 7.03, "B", {"1": (28.30, 7.03), "3": (28.30, 9.57)}),
    "J1": (15.0, 25.25, "B", {"1": (20.25, 23.4), "22": (9.75, 23.4)}),
    "U5": (26.94, 13.53, "B", {"2": (28.08, 13.53), "4": (25.80, 14.48), "5": (25.80, 12.58)}), "U6": (26.94, 18.00, "B", {"2": (28.08, 18.00), "4": (25.80, 18.95), "5": (25.80, 17.05)}),
    "U7": (26.94, 22.56, "B", {"2": (28.08, 22.56), "4": (25.80, 23.51), "5": (25.80, 21.61)}),
    "C12": (27.37, 11.36, "B", "h"), "C15": (27.37, 15.80, "B", "h"), "C16": (27.37, 20.40, "B", "h"),
    "R20": (25.30, 11.36, "B", "h"), "C14": (25.30, 15.80, "B", "h"), "C19": (25.30, 20.40, "B", "h"),
    "C20": (25.30, 24.90, "B", "h"),
    "C13": (23.90, 13.20, "B", "v"), "C17": (23.90, 17.80, "B", "v"), "C18": (24.10, 23.00, "B", "v"),
    "U2": (15.86, 9.24, "B", "any"), "C4": (12.55, 8.24, "B", "h"), "C5": (12.55, 9.72, "B", "h"),
    "R23": (11.16, 11.20, "B", "h"), "R24": (9.24, 11.20, "B", "h"),
    "C8": (14.81, 12.55, "B", "v"), "C9": (13.42, 12.55, "B", "v"),
    "C6": (20.40, 16.00, "B", "h"), "C7": (20.40, 13.86, "B", "h"), "C10": (9.42, 14.95, "B", "h"),
    "U1": (4.60, 12.77, "B", "any"), "C2": (1.20, 10.77, "B", "v"), "C3": (1.20, 14.77, "B", "v"),
    "R7": (2.90, 8.33, "B", "h"), "R8": (2.90, 7.20, "B", "h"), "R9": (7.45, 14.00, "B", "v"),
    "R17": (3.50, 16.00, "B", "h"), "R18": (5.80, 16.00, "B", "h"),
    "Y1": (8.65, 9.14, "B", "any"), "R25": (5.30, 7.60, "B", "h"), "C21": (7.45, 11.73, "B", "v"),
    "U4": (7.60, 21.30, "B", "any"), "C11": (7.50, 19.30, "B", "v"), "R1": (9.42, 20.00, "B", "h"),
    "C1": (5.40, 23.20, "B", "h"),
    "R10": (5.40, 22.08, "B", "h"), "R4": (3.10, 22.08, "B", "h"),
    "R5": (5.40, 20.95, "B", "h"), "R2": (3.10, 20.95, "B", "h"),
    "R6": (5.40, 19.73, "B", "h"), "R3": (3.10, 19.73, "B", "h"),
    "TP1": (9.16, 19.29, "F", "any"), "TP2": (10.76, 19.15, "F", "any"), "TP3": (7.50, 13.85, "F", "any"),
    "TP4": (7.50, 16.44, "F", "any"), "TP5": (12.41, 10.64, "F", "any"), "TP6": (22.50, 11.30, "F", "any"),
    "MP2": (3.5, 2.05, "F", "any"), "MP3": (26.5, 2.05, "F", "any"),
    "MP4": (3.5, 27.95, "F", "any"), "MP5": (26.5, 27.95, "F", "any"),
}
FIDUCIALS = [(1.18, 4.43), (1.19, 25.47), (28.86, 25.43)]  # present on both sides

NETCLASS = {
    "Power": ["P3V3", "P2V8", "P1V8", "P1V2", "HOST_IOVDD", "GND"],
    "MIPI": ["MIPI_D0_P", "MIPI_D0_N", "MIPI_CLK_P", "MIPI_CLK_N"],
}

def nets():
    out = {}
    for ref, c in COMP.items():
        for pin, net in c["pins"].items():
            if net:
                out.setdefault(net, []).append((ref, pin))
    return out

if __name__ == "__main__":
    n = nets()
    print(len(COMP), "components,", len(n), "nets")
    for k in sorted(n):
        print("%-16s %s" % (k, " ".join("%s.%s" % rp for rp in n[k])))
