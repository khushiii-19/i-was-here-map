import tkinter as tk
from tkinter import messagebox, filedialog
import shutil, os
from map_maker import save_place, load_places, delete_place, edit_place

# landscape palette
SKY, SUN = "#aedcf0", "#ffe9a8"
HILLS = ["#aed9a0", "#8fcb88", "#6fbc6a"]
BG, CARD, BORDER = "#fdfcf7", "#ffffff", "#e3ecdf"
DARK, LABEL, MUTED = "#2d5a3d", "#5e8a64", "#93b297"
SOFT_GREEN, SOFT_BLUE, SOFT_YELLOW = "#e4f3e0", "#ddf0fa", "#fdf3df"

FONT = lambda size, bold=False: ("Helvetica", size, "bold") if bold else ("Helvetica", size)

root = tk.Tk()
root.title("i was here ✈️")
root.geometry("420x720")
root.resizable(False, False)
root.configure(bg=BG)


# header
def draw_header():
    c = tk.Canvas(root, width=420, height=150, bg=SKY, highlightthickness=0)
    c.pack(fill="x")

    c.create_oval(330, 15, 378, 63, fill=SUN, outline="#ffd970", width=3)  # sun

    for x, y, w in [(30, 30, 60), (115, 55, 42)]:  # clouds
        c.create_oval(x, y, x + w, y + 16, fill="white", outline="white")
        c.create_oval(x + 18, y - 7, x + w - 10, y + 11, fill="white", outline="white")

    c.create_line(135, 52, 185, 42, fill="white", width=2, dash=(5, 4))  # plane trail
    c.create_text(200, 38, text="✈️", font=FONT(15))

    # rolling hills = big overlapping ovals
    hills = [(-60, 95, 200, 210), (200, 90, 500, 215), (40, 110, 400, 240)]
    for (x1, y1, x2, y2), color in zip(hills, HILLS):
        c.create_oval(x1, y1, x2, y2, fill=color, outline=color)

    c.create_text(20, 112, text="i was here", anchor="w", font=FONT(23, True), fill=DARK)
    c.create_text(21, 136, text="a little map of your big adventures",
                  anchor="w", font=FONT(10, True), fill="#47764f")

draw_header()

# scrollable body 
wrapper = tk.Frame(root, bg=BG)
wrapper.pack(fill="both", expand=True)

scroll_canvas = tk.Canvas(wrapper, bg=BG, highlightthickness=0)
scrollbar = tk.Scrollbar(wrapper, orient="vertical", command=scroll_canvas.yview)
scroll_canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
scroll_canvas.pack(side="left", fill="both", expand=True)

body = tk.Frame(scroll_canvas, bg=BG, padx=16)
scroll_canvas.create_window((0, 0), window=body, anchor="nw", width=404)

body.bind("<Configure>",
          lambda e: scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all")))

scroll_canvas.bind_all("<MouseWheel>",
          lambda e: scroll_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))


# widgets 
def entry(parent, placeholder, value=""):
    """Entry with placeholder behaviour built in."""
    e = tk.Entry(parent, font=FONT(11), bg=CARD, fg=DARK if value else MUTED,
                 insertbackground=DARK, relief="flat",
                 highlightthickness=1, highlightbackground="#d4e6cf",
                 highlightcolor=HILLS[2])
    e.insert(0, value or placeholder)
    e.placeholder = placeholder

    e.bind("<FocusIn>", lambda ev: (e.delete(0, "end"), e.config(fg=DARK))
           if e.get() == placeholder else None)
    e.bind("<FocusOut>", lambda ev: (e.insert(0, placeholder), e.config(fg=MUTED))
           if not e.get() else None)
    return e

def value_of(e):
    """Get the real value of an entry, ignoring its placeholder."""
    text = e.get().strip()
    return "" if text == e.placeholder else text

def label(parent, text, pady=(8, 3)):
    tk.Label(parent, text=text, font=FONT(9, True), bg=BG, fg=LABEL).pack(anchor="w", pady=pady)

def tag(parent, text, **pack_args):
    f = tk.Frame(parent, bg=SOFT_GREEN, padx=11, pady=4)
    f.pack(**pack_args)
    tk.Label(f, text=text, font=FONT(9, True), bg=SOFT_GREEN, fg="#3d7a4a").pack()

def button(parent, text, bg, fg, command, **pack_args):
    b = tk.Button(parent, text=text, font=FONT(12, True), bg=bg, fg=fg,
                  relief="flat", bd=0, pady=11, cursor="hand2", command=command)
    b.pack(**pack_args)
    return b

def pick_photo(target_entry):
    path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png")])
    if path:
        target_entry.delete(0, "end")
        target_entry.insert(0, path)
        target_entry.config(fg=DARK)

def store_photo(path):
    """Copy a chosen photo into photos/ and return just the filename."""
    if not path:
        return ""
    name = os.path.basename(path)
    if os.path.exists(path):                     # full path chosen via Browse
        shutil.copy(path, f"photos/{name}")
    return name


# add place form 
tag(body, "✈️  add a new place", anchor="w", pady=(14, 8))

row = tk.Frame(body, bg=BG)
row.pack(fill="x", pady=(0, 6))

left = tk.Frame(row, bg=BG); left.pack(side="left", expand=True, fill="x", padx=(0, 6))
tk.Label(left, text="City", font=FONT(9, True), bg=BG, fg=LABEL).pack(anchor="w")
city_in = entry(left, "e.g. Dehradun"); city_in.pack(fill="x", ipady=7, pady=(3, 0))

right = tk.Frame(row, bg=BG); right.pack(side="right", expand=True, fill="x")
tk.Label(right, text="Country", font=FONT(9, True), bg=BG, fg=LABEL).pack(anchor="w")
country_in = entry(right, "e.g. India"); country_in.pack(fill="x", ipady=7, pady=(3, 0))

label(body, "Memory")
memory_in = entry(body, "What made this place special?")
memory_in.pack(fill="x", ipady=7)

label(body, "Photo  (optional)")
photo_row = tk.Frame(body, bg=BG); photo_row.pack(fill="x")
photo_in = entry(photo_row, "No photo selected")
photo_in.pack(side="left", expand=True, fill="x", ipady=7, padx=(0, 8))
tk.Button(photo_row, text="🌻 Browse", font=FONT(10, True), bg=SOFT_YELLOW,
          fg="#a4761c", relief="flat", padx=10, pady=6, cursor="hand2",
          command=lambda: pick_photo(photo_in)).pack(side="right")


def add_place():
    city, country, memory = value_of(city_in), value_of(country_in), value_of(memory_in)

    if not (city and country and memory):
        messagebox.showerror("Oops!", "City, country and memory are all needed 💭")
        return

    if save_place(city, country, memory, store_photo(value_of(photo_in))) is False:
        messagebox.showerror("Not found!", f"Couldn't find {city}, {country} on the map 😕")
        return

    for e in (city_in, country_in, memory_in, photo_in):   # reset form
        e.delete(0, "end")
        e.insert(0, e.placeholder)
        e.config(fg=MUTED)

    refresh()
    messagebox.showinfo("Pinned! 📍", f"{city} has been added to your map!")

button(body, "📍   Pin this place", HILLS[2], "white", add_place, fill="x", pady=(14, 0))
tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=14)


# saved places
header_row = tk.Frame(body, bg=BG)
header_row.pack(fill="x", pady=(0, 8))
tag(header_row, "🌍  places visited", side="left")
count = tk.Label(header_row, text="0 pins", font=FONT(9, True),
                 bg=SOFT_BLUE, fg="#2a6a8f", padx=11, pady=4)
count.pack(side="right")

places_box = tk.Frame(body, bg=BG)
places_box.pack(fill="x")

ICONS = {  # keyword -> icon for the place cards
    "🏔️": ["mountain", "hill", "trek", "snow", "peak"],
    "🏖️": ["beach", "sea", "ocean", "coast"],
    "🏠": ["home", "family", "born", "grew"],
    "🎓": ["college", "uni", "campus", "chaos"],
    "🍜": ["food", "eat", "cafe", "chai"],
    "🛕": ["temple", "mosque", "church", "heritage"],
}

def icon_for(memory):
    for icon, words in ICONS.items():
        if any(w in memory.lower() for w in words):
            return icon
    return "📍"


def edit_window(index):
    place = load_places()[index]

    win = tk.Toplevel(root)
    win.title("Edit place")
    win.geometry("350x400")
    win.configure(bg=BG)
    win.grab_set()

    tk.Label(win, text=f"✏️  Edit: {place['city']}", font=FONT(14, True),
             bg=BG, fg=DARK).pack(pady=(16, 12))

    form = tk.Frame(win, bg=BG, padx=20)
    form.pack(fill="x")

    fields = {}
    for key, title in [("city", "City"), ("country", "Country"), ("memory", "Memory")]:
        tk.Label(form, text=title, font=FONT(9, True), bg=BG, fg=LABEL).pack(anchor="w")
        fields[key] = entry(form, title, value=place[key])
        fields[key].pack(fill="x", ipady=7, pady=(3, 8))

    tk.Label(form, text="Photo", font=FONT(9, True), bg=BG, fg=LABEL).pack(anchor="w")
    photo_line = tk.Frame(form, bg=BG); photo_line.pack(fill="x", pady=(3, 8))
    fields["photo"] = entry(photo_line, "No photo", value=place.get("photo", ""))
    fields["photo"].pack(side="left", expand=True, fill="x", ipady=7, padx=(0, 8))
    tk.Button(photo_line, text="🌻", font=FONT(12), bg=SOFT_YELLOW, fg="#a4761c",
              relief="flat", padx=8, cursor="hand2",
              command=lambda: pick_photo(fields["photo"])).pack(side="right")

    def save():
        values = {k: value_of(e) for k, e in fields.items()}
        if not (values["city"] and values["country"] and values["memory"]):
            messagebox.showerror("Oops!", "City, country and memory can't be empty!")
            return
        values["photo"] = store_photo(values["photo"])
        edit_place(index, **values)
        win.destroy()
        refresh()

    button(form, "💾   Save changes", HILLS[2], "white", save, fill="x", pady=(10, 0))


def remove(index, city):
    if messagebox.askyesno("Delete place?", f"Remove {city} from your map?"):
        delete_place(index)
        refresh()


def refresh():
    for w in places_box.winfo_children():
        w.destroy()

    places = load_places()
    count.config(text=f"{len(places)} pins")

    if not places:
        tk.Label(places_box, text="No places yet — add your first pin! ✈️",
                 font=FONT(9), bg=BG, fg=MUTED).pack(pady=10)
        return

    fills = [SOFT_GREEN, SOFT_BLUE, SOFT_YELLOW]
    for i, place in enumerate(places):
        card = tk.Frame(places_box, bg=CARD, highlightthickness=1,
                        highlightbackground=BORDER)
        card.pack(fill="x", pady=4, ipady=6)

        tk.Label(card, text=icon_for(place["memory"]), font=FONT(15),
                 bg=fills[i % 3], width=3).pack(side="left", padx=(10, 8), pady=2)

        info = tk.Frame(card, bg=CARD)
        info.pack(side="left", fill="x", expand=True)
        tk.Label(info, text=f"{place['city']}, {place['country']}", font=FONT(11, True),
                 bg=CARD, fg=DARK, anchor="w").pack(fill="x")
        tk.Label(info, text=place["memory"], font=FONT(9),
                 bg=CARD, fg=MUTED, anchor="w").pack(fill="x")

        if place.get("photo"):
            tk.Label(card, text="📸", font=FONT(12), bg=CARD).pack(side="right", padx=(0, 4))

        tk.Button(card, text="✏️", font=FONT(11), bg=SOFT_BLUE, relief="flat",
                  padx=6, cursor="hand2",
                  command=lambda i=i: edit_window(i)).pack(side="right", padx=2)
        tk.Button(card, text="🗑️", font=FONT(11), bg="#fce8e8", relief="flat",
                  padx=6, cursor="hand2",
                  command=lambda i=i, c=place["city"]: remove(i, c)).pack(side="right")

refresh()


# map
import webbrowser

def open_map():
    from map_maker import generate_map
    generate_map()
    webbrowser.open(os.path.abspath("output/my_map.html"))

button(body, "🗺️   Open my map", SOFT_BLUE, "#2a6a8f", open_map, fill="x", pady=(14, 18))

root.mainloop()