
import requests
import os
import time
import json
import itertools
import threading
import ipaddress
import webbrowser

from datetime import datetime
from colorama import Fore, Style, init

init(autoreset=True)

is_run = False
url = "https://ipwho.is/"
c = True
is_loading = False

run_data = None
ip_run = None
request_time = 0

history = []
cache = {}

R = Fore.RED
G = Fore.GREEN
Y = Fore.YELLOW
C = Fore.CYAN
M = Fore.MAGENTA
W = Fore.WHITE
RESET = Style.RESET_ALL
BRIGHT = Style.BRIGHT


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def line():
    print(C + "═" * 60 + RESET)


def pause():
    input(f"\n{Y}Press ENTER to continue...{RESET}")


def fetch_ip(ip=""):
    global request_time

    start_time = time.perf_counter()

    response = requests.get(
        f"{url}{ip}",
        timeout=15
    )

    response.raise_for_status()

    request_time = time.perf_counter() - start_time

    data = response.json()

    if data.get("success"):
        return data

    raise ValueError(data.get("message", "Unknown API error"))


def get_ip():
    global run_data

    ip = input(
        f"\n{Y}Please enter IP (Press ENTER for auto-detect): {W}"
    ).strip()

    if ip == "":
        try:
            print(f"\n{C}[+] Detecting your public IP...{RESET}")

            run_data = fetch_ip()

            print(f"{G}[+] Your IP: {run_data.get('ip')}{RESET}")

            return run_data.get("ip")

        except requests.exceptions.RequestException as e:
            print(f"{R}[!] Connection error: {e}{RESET}")
            pause()
            return None

        except ValueError as e:
            print(f"{R}[!] API Error: {e}{RESET}")
            pause()
            return None

    try:
        ipaddress.ip_address(ip)
        return ip

    except ValueError:
        print(f"{R}[!] Invalid IP address!{RESET}")
        pause()
        return None


def spinner():
    global is_loading

    for i in itertools.cycle(["|", "/", "-", "\\"]):
        if not is_loading:
            break

        print(
            f"\r{C}[{i}] Processing request...{RESET}",
            end="",
            flush=True
        )

        time.sleep(0.1)

    print("\r" + " " * 60 + "\r", end="")


def start_spinner():
    global is_loading

    is_loading = True

    thread = threading.Thread(target=spinner)
    thread.start()

    return thread


def stop_spinner(thread):
    global is_loading

    is_loading = False
    thread.join()


def get_data():
    global run_data
    global request_time
    global history

    if ip_run in cache:
        run_data = cache[ip_run]

        print(f"\n{G}[+] Loaded from cache!{RESET}")

        return run_data

    thread = start_spinner()

    try:
        run_data = fetch_ip(ip_run)

        stop_spinner(thread)

        cache[ip_run] = run_data

        history.append({
            "ip": run_data.get("ip"),
            "country": run_data.get("country"),
            "city": run_data.get("city"),
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

        print(
            f"\n{G}[+] Request completed in {request_time:.3f} seconds!{RESET}"
        )

        return run_data

    except Exception:
        stop_spinner(thread)
        raise


def display_data(data):

    connection = data.get("connection") or {}
    timezone = data.get("timezone") or {}

    clear()

    line()

    print(f"{M}{BRIGHT}                 IP INFORMATION{RESET}")

    line()

    print(f"\n{C}{BRIGHT} [ NETWORK INFORMATION ]{RESET}\n")

    network = {
        "IP Address": data.get("ip"),
        "IP Version": "IPv6" if ":" in data.get("ip", "") else "IPv4",
        "ISP": connection.get("isp"),
        "Organization": connection.get("org"),
        "ASN": connection.get("asn"),
        "Domain": connection.get("domain")
    }

    for key, value in network.items():
        print(f" {Y}{key:<20}{RESET}: {W}{value or 'N/A'}")

    line()

    print(f"\n{C}{BRIGHT} [ LOCATION INFORMATION ]{RESET}\n")

    location = {
        "Country": data.get("country"),
        "Country Code": data.get("country_code"),
        "Continent": data.get("continent"),
        "Region": data.get("region"),
        "City": data.get("city"),
        "Postal Code": data.get("postal"),
        "Latitude": data.get("latitude"),
        "Longitude": data.get("longitude")
    }

    for key, value in location.items():
        print(f" {Y}{key:<20}{RESET}: {W}{value or 'N/A'}")

    line()

    print(f"\n{C}{BRIGHT} [ TIMEZONE INFORMATION ]{RESET}\n")

    time_data = {
        "Timezone": timezone.get("id"),
        "UTC Offset": timezone.get("utc"),
        "Current Time": timezone.get("current_time")
    }

    for key, value in time_data.items():
        print(f" {Y}{key:<20}{RESET}: {W}{value or 'N/A'}")

    line()

    print(f"\n{C}{BRIGHT} [ IP ANALYSIS ]{RESET}\n")

    try:
        ip_obj = ipaddress.ip_address(data.get("ip"))

        if ip_obj.is_global:
            status = "Public IP"
        elif ip_obj.is_private:
            status = "Private IP"
        elif ip_obj.is_loopback:
            status = "Loopback IP"
        else:
            status = "Reserved / Special IP"

        print(f" {Y}{'IP Classification':<20}{RESET}: {G}{status}")

        print(
            f" {Y}{'Global Address':<20}{RESET}: "
            f"{G if ip_obj.is_global else R}{ip_obj.is_global}"
        )

    except ValueError:
        print(f" {R}[!] Could not classify IP!{RESET}")

    print(f"\n{Y}API Response Time:{W} {request_time:.3f} seconds")

    line()

    print(f"\n{G}{BRIGHT}[+] Information retrieved successfully!{RESET}")

    line()


def display_all_data(data, level=0):

    for key, value in data.items():

        space = "  " * level

        if isinstance(value, dict):

            print(f"\n{C}{BRIGHT}{space}[ {key.upper()} ]{RESET}")

            display_all_data(value, level + 1)

        elif isinstance(value, list):

            print(f"\n{C}{BRIGHT}{space}[ {key.upper()} ]{RESET}")

            for item in value:

                if isinstance(item, dict):
                    display_all_data(item, level + 1)

                else:
                    print(f"{Y}{space}  - {W}{item}")

        else:

            if value is None or value == "":
                value = "N/A"

            print(
                f"{Y}{space}{key.replace('_', ' ').title():<22}{RESET}: {W}{value}"
            )


def open_maps(data):

    latitude = data.get("latitude")
    longitude = data.get("longitude")

    if latitude is not None and longitude is not None:

        google_maps = f"https://www.google.com/maps?q={latitude},{longitude}"

        webbrowser.open(google_maps)

        print(f"\n{G}[+] Google Maps opened successfully!{RESET}")

        print(f"{C}[+] Latitude: {latitude}{RESET}")
        print(f"{C}[+] Longitude: {longitude}{RESET}")

    else:

        print(f"\n{R}[!] Coordinates are not available!{RESET}")


def save_json(data):

    os.makedirs("reports", exist_ok=True)

    filename = data.get("ip", "unknown").replace(":", "_")

    filename = f"reports/{filename}.json"

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    print(f"\n{G}[+] JSON report saved successfully!{RESET}")
    print(f"{C}[+] File: {filename}{RESET}")


def save_txt(data):

    os.makedirs("reports", exist_ok=True)

    filename = data.get("ip", "unknown").replace(":", "_")

    filename = f"reports/{filename}.txt"

    with open(filename, "w", encoding="utf-8") as file:

        file.write("=" * 60 + "\n")
        file.write("                 IPYab REPORT\n")
        file.write("=" * 60 + "\n\n")

        file.write(f"Generated: {datetime.now()}\n\n")

        def write_data(items, level=0):

            for key, value in items.items():

                space = "  " * level

                if isinstance(value, dict):

                    file.write(f"\n{space}[ {key.upper()} ]\n")

                    write_data(value, level + 1)

                elif isinstance(value, list):

                    file.write(f"\n{space}[ {key.upper()} ]\n")

                    for item in value:

                        if isinstance(item, dict):
                            write_data(item, level + 1)
                        else:
                            file.write(f"{space}  - {item}\n")

                else:

                    file.write(
                        f"{space}{key.replace('_', ' ').title():<22}: "
                        f"{value if value is not None else 'N/A'}\n"
                    )

        write_data(data)

        file.write("\n" + "=" * 60)

    print(f"\n{G}[+] TXT report saved successfully!{RESET}")
    print(f"{C}[+] File: {filename}{RESET}")


def show_history():

    clear()

    line()

    print(f"{M}{BRIGHT}                 IP HISTORY{RESET}")

    line()

    if not history:

        print(f"\n{Y}[!] No history available!{RESET}")

    else:

        for index, item in enumerate(history, start=1):

            print(f"\n{C}[{index}] IP: {W}{item['ip']}")
            print(f"{Y}    Country: {W}{item['country']}")
            print(f"{Y}    City: {W}{item['city']}")
            print(f"{Y}    Date: {W}{item['time']}")

            line()

    pause()


def check_ip_type():

    try:

        ip_obj = ipaddress.ip_address(ip_run)

        if ip_obj.is_global:
            return "Public IP"

        elif ip_obj.is_private:
            return "Private IP"

        elif ip_obj.is_loopback:
            return "Loopback IP"

        else:
            return "Reserved / Special IP"

    except ValueError:
        return "Unknown"


def menu():

    clear()

    print(M + BRIGHT + """
       ╔════════════════════════════════════════════╗
       ║                                            ║
       ║                IPYab v3.0                  ║
       ║          IP INTELLIGENCE TOOL              ║
       ║                                            ║
       ╠════════════════════════════════════════════╣
       ║                                            ║
       ║   [1] Change IP                            ║
       ║   [2] Get IP Information                   ║
       ║   [3] Open Location in Google Maps         ║
       ║   [4] Show All Information                 ║
       ║   [5] Export JSON Report                   ║
       ║   [6] Export TXT Report                    ║
       ║   [7] Refresh IP Information               ║
       ║   [8] Show IP History                      ║
       ║   [9] Exit                                 ║
       ║                                            ║
       ╚════════════════════════════════════════════╝
    """ + RESET)

    line()

    print(f"{G}[+] Current IP: {W}{ip_run}{RESET}")
    print(f"{G}[+] IP Type: {W}{check_ip_type()}{RESET}")

    if ip_run in cache:
        print(f"{G}[+] Cache: Enabled{RESET}")
    else:
        print(f"{Y}[+] Cache: Not loaded{RESET}")

    line()


while c:

    if not is_run:

        clear()

        print(M + BRIGHT + """
    ██╗██████╗ ██╗   ██╗ █████╗ ██████╗
    ██║██╔══██╗╚██╗ ██╔╝██╔══██╗██╔══██╗
    ██║██████╔╝ ╚████╔╝ ███████║██████╔╝
    ██║██╔═══╝   ╚██╔╝  ██╔══██║██╔══██╗
    ██║██║        ██║   ██║  ██║██████╔╝
    ╚═╝╚═╝        ╚═╝   ╚═╝  ╚═╝╚═════╝
        """ + RESET)

        line()

        print(f"{W}{BRIGHT}              Welcome to IPYab!{RESET}")
        print(f"{C}          IP Intelligence Tool{RESET}")

        line()

        print(f"\n{G}[+] Version:{W} 3.0")
        print(f"{G}[+] API:{W} IPWho.is")
        print(f"{G}[+] Status:{W} Ready")

        line()

        time.sleep(1)

        ip_run = get_ip()

        if ip_run is None:
            continue

        is_run = True

    menu()

    choise = input(f"\n{Y}Your choice: {W}").strip()

    if choise == "1":

        clear()

        print(f"{C}{BRIGHT}              CHANGE IP{RESET}")

        line()

        new_ip = get_ip()

        if new_ip is not None:

            ip_run = new_ip
            run_data = None

            print(f"\n{G}[+] IP changed successfully!{RESET}")

        pause()

        continue

    if choise == "2":

        try:

            if run_data is None:
                run_data = get_data()

            display_data(run_data)

            pause()

        except requests.exceptions.Timeout:
            print(f"\n{R}[!] Request timed out!{RESET}")
            pause()

        except requests.exceptions.ConnectionError:
            print(f"\n{R}[!] Connection failed!{RESET}")
            pause()

        except requests.exceptions.HTTPError as e:
            print(f"\n{R}[!] HTTP Error: {e}{RESET}")
            pause()

        except requests.exceptions.RequestException as e:
            print(f"\n{R}[!] Request Error: {e}{RESET}")
            pause()

        except ValueError as e:
            print(f"\n{R}[!] API Error: {e}{RESET}")
            pause()

    if choise == "3":

        try:

            if run_data is None:
                run_data = get_data()

            clear()

            line()

            print(f"{M}{BRIGHT}          GOOGLE MAPS LOCATION{RESET}")

            line()

            open_maps(run_data)

            pause()

        except requests.exceptions.RequestException as e:
            print(f"\n{R}[!] Request Error: {e}{RESET}")
            pause()

        except ValueError as e:
            print(f"\n{R}[!] API Error: {e}{RESET}")
            pause()

    if choise == "4":

        try:

            if run_data is None:
                run_data = get_data()

            clear()

            line()

            print(f"{M}{BRIGHT}             ALL IP INFORMATION{RESET}")

            line()

            display_all_data(run_data)

            line()

            print(f"\n{G}[+] All information displayed!{RESET}")

            pause()

        except requests.exceptions.RequestException as e:
            print(f"\n{R}[!] Request Error: {e}{RESET}")
            pause()

        except ValueError as e:
            print(f"\n{R}[!] API Error: {e}{RESET}")
            pause()

    if choise == "5":

        try:

            if run_data is None:
                run_data = get_data()

            clear()

            save_json(run_data)

            pause()

        except (requests.exceptions.RequestException, ValueError) as e:
            print(f"\n{R}[!] Error: {e}{RESET}")
            pause()

    if choise == "6":

        try:

            if run_data is None:
                run_data = get_data()

            clear()

            save_txt(run_data)

            pause()

        except (requests.exceptions.RequestException, ValueError) as e:
            print(f"\n{R}[!] Error: {e}{RESET}")
            pause()

    if choise == "7":

        try:

            cache.pop(ip_run, None)

            run_data = None

            run_data = get_data()

            print(f"\n{G}[+] Information refreshed successfully!{RESET}")

            pause()

        except requests.exceptions.RequestException as e:
            print(f"\n{R}[!] Request Error: {e}{RESET}")
            pause()

        except ValueError as e:
            print(f"\n{R}[!] API Error: {e}{RESET}")
            pause()

    if choise == "8":

        show_history()

    if choise == "9":

        clear()

        line()

        print(M + BRIGHT + """
             THANK YOU FOR USING IPYab!

                    Goodbye! 👋
        """ + RESET)

        line()

        c = False

        break

    if choise not in ["1", "2", "3", "4", "5", "6", "7", "8", "9"]:

        print(f"\n{R}[!] Invalid choice! Please try again.{RESET}")

        time.sleep(1)
