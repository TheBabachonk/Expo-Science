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
    "#FFB3BA", "#FFDFBA", "#FFFFBA", "#BAFFC9", "#BAE1FF",
    "#4a342c", # Base dark brown
    "#3e3135", # Deepening to a bruised purple-brown
    "#2d252a", # Almost black/purple
    "#5c4b51", # Grey-ish purple cast
    "#dcb5a0", # Base light tone
    "#a68c92", # Sickly grey-mauve
    "#6d5c66", # Deep cold blue/grey
    "#4e4652", # Almost slate-blue
    "#c69e78", # Base olive
    "#8a7d75", # Ashy/Grey-olive
    "#655d64", # Bruised mauve
    "#3f3a44", # MISSING COMMA FIXED HERE
    "#4d3336", 
    "#3d2a2d", 
    "#2e1e21", 
    "#1f1215",
    "#4b6e82", 
    "#3a5665", 
    "#2a3d48", 
    "#1d2a33", # MISSING COMMA FIXED HERE
    "#9c9489", 
    "#8c8780", 
    "#7d7871", 
    "#6e6964", # MISSING COMMA FIXED HERE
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
    "#3B2F2F", "#5A3E2B", "#7A4A2B", "#8B5A33",
    "#8E6B3A", "#9A7F50", "#806B4A",
    "#486b45", "#6AA06A", "#88C08F",
    "#244E9C", "#4A90E2", "#A7C7E7",
    "#8E8F91", "#B4B7BA",
    "#C79A2B", "#D4A24A",
]

scleratones = [
    "#FFFFFF", "#FEFDF8", "#F8F5ED", "#F2EDE1",
    "#EFE6D5", "#F4E5C1", "#F9E4B0",
    "#F7D9C6", "#F3D1CF", "#EBC7C9"
]

hairtones = [
    "#000000", "#2C1608", "#4B2E1E", "#6B3F1D",
    "#8D5524", "#A66E3A", "#B86B3A", "#C56A37",
    "#DDA15E", "#E6C28C", "#F1D7B4", "#F8EAD8",
    "#C2B280", "#B88E68", "#9E7B6A", "#A89F91",
    "#808080", "#FFFFFF", "#6A4E42",
]

fucked_liptones = [
    "#2e1a22", "#3b243b", # Cyanotic
    "#1a0d0d", # Necrotic
    "#660000", "#8b0000", # Dried blood
    "#a38585", "#8c7373"  # Pale
]

fucked_teethtones = [
    "#4d3b2a", "#2b1d0e", # Rotting
    "#d4c483", "#bfaf69", # Stained
    "#a83232", "#5e1a1a", # Blood
    "#3d3d3d"           # Dead
]

fucked_scleratones = [
    "#f2e529", "#d9c527", # Jaundice
    "#ffb3b3", "#ff4d4d", # Bloodshot
    "#e0e09d",            # Infected
    "#8c8c8c", "#666666"  # Clouded
]

fucked_iristones = [
    "#e6e6e6", "#b3b3b3", # Cataracts
    "#5d6b2c", "#3d4523", # Infected
    "#0f0f0f",            # Blown out
    "#7a0012"             # Bleeding
]

fucked_hairtones = [
    "#4d4637", # Dirty
    "#5e6351", # Moldy
    "#333333", # Thinning
    "#e3dcc1"  # Unhealthy
]