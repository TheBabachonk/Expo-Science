from PIL import ImageColor

colors = list(ImageColor.colormap.keys())

skintones = [
    "#FFF1E6",
    "#FFE0CC",
    "#FFD1A9",
    "#F1C27D",
    "#E0AC69",
    "#C68642",
    "#A66E3A",
    "#8D5524",
    "#6B3F1D",
    "#4B2E1E",
]

fucked_skin = [
    "#FFB3BA",
    "#FFDFBA",
    "#FFFFBA",
    "#BAFFC9",
    "#BAE1FF",
    "#FFB3BA",
    "#FFDFBA",
    "#FFFFBA",
    "#BAFFC9",
    "#BAE1FF",
    "#4a342c", # Base dark brown
    "#3e3135", # Deepening to a bruised purple-brown
    "#2d252a", # Almost black/purple (asphyxiation)
    "#5c4b51", # Grey-ish purple cast
    "#dcb5a0", # Base light tone
    "#a68c92", # Sickly grey-mauve
    "#6d5c66", # Deep cold blue/grey
    "#4e4652", # Almost slate-blue (late stage)
    "#c69e78", # Base olive
    "#8a7d75", # Ashy/Grey-olive
    "#655d64", # Bruised mauve
    "#3f3a44"  # Deep, cold, stagnant tone
    "#4d3336", 
    "#3d2a2d", 
    "#2e1e21", 
    "#1f1215",
    "#4b6e82", 
    "#3a5665", 
    "#2a3d48", 
    "#1d2a33"
    "#9c9489", 
    "#8c8780", 
    "#7d7871", 
    "#6e6964",
    "#c4b57d", 
    "#d1c28c", 
    "#e0d19b", 
]
liptones = [
    "#FFB3BA",
    "#4B2E1E",
    "#FF0000",
    "#FF69B4",
    "#FF1493",
    "#A66E3A",
    "#8D5524",
    "#6B3F1D",
]

teethtones = [
    "#FFFFFF",
    "#FEFEFE",
    "#FFF9E6",
    "#F8F7EE",
    "#F0E8D0",
    "#EFE7CD",
]

iristones = [
    # Browns
    "#3B2F2F",  # dark brown
    "#5A3E2B",  # medium brown
    "#7A4A2B",  # light brown
    "#8B5A33",  # warm brown
    # Hazel (mixes of brown/green/gold)
    "#8E6B3A",  # hazel warm
    "#9A7F50",  # hazel light
    "#806B4A",  # hazel greenish
    # Greens
    "#486b45",  # deep green
    "#6AA06A",  # green
    "#88C08F",  # light green
    # Blues
    "#244E9C",  # deep blue
    "#4A90E2",  # medium blue
    "#A7C7E7",  # light blue
    # Greys
    "#8E8F91",  # grey
    "#B4B7BA",  # light grey
    # Amber/golden
    "#C79A2B",  # amber
    "#D4A24A",  # golden
]

scleratones = [
"#FFFFFF", "#FEFDF8", "#F8F5ED", "#F2EDE1",
"#EFE6D5", "#F4E5C1", "#F9E4B0",
"#F7D9C6", "#F3D1CF", "#EBC7C9"
]

hairtones = [
    "#000000",  # black
    "#2C1608",  # very dark brown
    "#4B2E1E",  # dark brown
    "#6B3F1D",  # medium brown
    "#8D5524",  # light brown
    "#A66E3A",  # chestnut
    "#B86B3A",  # auburn
    "#C56A37",  # copper
    "#DDA15E",  # honey blonde
    "#E6C28C",  # golden blonde
    "#F1D7B4",  # light/blonde
    "#F8EAD8",  # platinum/blonde
    "#C2B280",  # dirty/blonde
    "#B88E68",  # strawberry blonde
    "#9E7B6A",  # sandy
    "#A89F91",  # ash/greyish blonde
    "#808080",  # grey
    "#FFFFFF",  # white
    "#6A4E42",  # hazel-ish (warm brown)
]

fucked_liptones = [
    "#2e1a22", "#3b243b", # Cyanotic (blue/purple lips)
    "#1a0d0d", # Necrotic black
    "#660000", "#8b0000", # Dried blood
    "#a38585", "#8c7373"  # Deathly pale/faded
]

fucked_teethtones = [
    "#4d3b2a", "#2b1d0e", # Rotting/Decayed
    "#d4c483", "#bfaf69", # Heavy plaque/Tobacco stain
    "#a83232", "#5e1a1a", # Blood-stained
    "#3d3d3d"           # Dead teeth
]

fucked_scleratones = [
    "#f2e529", "#d9c527", # Jaundice (Yellow)
    "#ffb3b3", "#ff4d4d", # Bloodshot/Hemorrhaged
    "#e0e09d",            # Infected/Pustule yellow
    "#8c8c8c", "#666666"  # Clouded/Dead
]

fucked_iristones = [
    "#e6e6e6", "#b3b3b3", # Cataracts (Milky white)
    "#5d6b2c", "#3d4523", # Infected green/pus
    "#0f0f0f",            # Blown out pupil/Void
    "#7a0012"             # Internal bleeding red
]

fucked_hairtones = [
    "#4d4637", # Greasy/Dirty brown
    "#5e6351", # Moldy/Fungus green-grey
    "#333333", # Thinning/Ashy
    "#e3dcc1"  # Unhealthy yellowish-white
]