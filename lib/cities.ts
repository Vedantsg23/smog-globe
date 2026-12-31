export type City = {
  id: string;
  /** the name CPCB uses, and the English line on the station board */
  name: string;
  hi: string;
  /** the name in the state's own language, when that isn't Hindi */
  local?: string;
  script?: "bangla" | "gujarati" | "gurmukhi" | "kannada" | "malayalam" | "tamil" | "telugu" | "devanagari" | "urdu";
  state: string;
  /** which miniature stands in the globe */
  model: string;
  place: string;
};

export const CITIES: City[] = [
  { id: "delhi", name: "Delhi", hi: "दिल्ली", state: "Delhi", model: "delhi", place: "India Gate" },
  { id: "mumbai", name: "Mumbai", hi: "मुंबई", state: "Maharashtra", model: "mumbai", place: "Gateway of India" },
  { id: "bengaluru", name: "Bengaluru", hi: "बेंगलुरु", local: "ಬೆಂಗಳೂರು", script: "kannada", state: "Karnataka", model: "bengaluru", place: "Vidhana Soudha" },
  { id: "hyderabad", name: "Hyderabad", hi: "हैदराबाद", local: "హైదరాబాద్", script: "telugu", state: "Telangana", model: "hyderabad", place: "Charminar" },
  { id: "chennai", name: "Chennai", hi: "चेन्नई", local: "சென்னை", script: "tamil", state: "Tamil Nadu", model: "chennai", place: "Kapaleeshwarar Temple" },
  { id: "kolkata", name: "Kolkata", hi: "कोलकाता", local: "কলকাতা", script: "bangla", state: "West Bengal", model: "kolkata", place: "Howrah Bridge" },
  { id: "pune", name: "Pune", hi: "पुणे", state: "Maharashtra", model: "pune", place: "Shaniwar Wada" },
  { id: "ahmedabad", name: "Ahmedabad", hi: "अहमदाबाद", local: "અમદાવાદ", script: "gujarati", state: "Gujarat", model: "ahmedabad", place: "Teen Darwaza" },
  { id: "jaipur", name: "Jaipur", hi: "जयपुर", state: "Rajasthan", model: "jaipur", place: "Hawa Mahal" },
  { id: "lucknow", name: "Lucknow", hi: "लखनऊ", state: "Uttar Pradesh", model: "lucknow", place: "Rumi Darwaza" },
  { id: "patna", name: "Patna", hi: "पटना", state: "Bihar", model: "patna", place: "Golghar" },
  { id: "agra", name: "Agra", hi: "आगरा", state: "Uttar Pradesh", model: "agra", place: "Taj Mahal" },
  { id: "varanasi", name: "Varanasi", hi: "वाराणसी", state: "Uttar Pradesh", model: "varanasi", place: "the ghats" },
  { id: "amritsar", name: "Amritsar", hi: "अमृतसर", local: "ਅੰਮ੍ਰਿਤਸਰ", script: "gurmukhi", state: "Punjab", model: "amritsar", place: "Golden Temple" },
  { id: "chandigarh", name: "Chandigarh", hi: "चंडीगढ़", local: "ਚੰਡੀਗੜ੍ਹ", script: "gurmukhi", state: "Chandigarh", model: "chandigarh", place: "Palace of Assembly" },
  { id: "nagpur", name: "Nagpur", hi: "नागपुर", local: "नागपूर", script: "devanagari", state: "Maharashtra", model: "nagpur", place: "Deekshabhoomi" },
  { id: "srinagar", name: "Srinagar", hi: "श्रीनगर", local: "سری نگر", script: "urdu", state: "Jammu and Kashmir", model: "srinagar", place: "Dal Lake" },
  { id: "visakhapatnam", name: "Visakhapatnam", hi: "विशाखापत्तनम", local: "విశాఖపట్నం", script: "telugu", state: "Andhra Pradesh", model: "visakhapatnam", place: "Kursura submarine" },
  { id: "guwahati", name: "Guwahati", hi: "गुवाहाटी", local: "গুৱাহাটী", script: "bangla", state: "Assam", model: "guwahati", place: "Kamakhya Temple" },
  { id: "thiruvananthapuram", name: "Thiruvananthapuram", hi: "तिरुवनंतपुरम", local: "തിരുവനന്തപുരം", script: "malayalam", state: "Kerala", model: "thiruvananthapuram", place: "Padmanabhaswamy Temple" },
  { id: "howrah", name: "Howrah", hi: "हावड़ा", local: "হাওড়া", script: "bangla", state: "West Bengal", model: "kolkata", place: "Howrah Bridge" },
  { id: "kanpur", name: "Kanpur", hi: "कानपुर", state: "Uttar Pradesh", model: "city1", place: "the city" },
  { id: "prayagraj", name: "Prayagraj", hi: "प्रयागराज", state: "Uttar Pradesh", model: "city3", place: "the city" },
  { id: "ghaziabad", name: "Ghaziabad", hi: "गाज़ियाबाद", state: "Uttar Pradesh", model: "city1", place: "the city" },
  { id: "noida", name: "Noida", hi: "नोएडा", state: "Uttar Pradesh", model: "city2", place: "the city" },
  { id: "gurugram", name: "Gurugram", hi: "गुरुग्राम", state: "Haryana", model: "city2", place: "the city" },
  { id: "meerut", name: "Meerut", hi: "मेरठ", state: "Uttar Pradesh", model: "city3", place: "the city" },
  { id: "ludhiana", name: "Ludhiana", hi: "लुधियाना", local: "ਲੁਧਿਆਣਾ", script: "gurmukhi", state: "Punjab", model: "city1", place: "the city" },
  { id: "jodhpur", name: "Jodhpur", hi: "जोधपुर", state: "Rajasthan", model: "city3", place: "the city" },
  { id: "udaipur", name: "Udaipur", hi: "उदयपुर", state: "Rajasthan", model: "city1", place: "the city" },
  { id: "kota", name: "Kota", hi: "कोटा", state: "Rajasthan", model: "city3", place: "the city" },
  { id: "gwalior", name: "Gwalior", hi: "ग्वालियर", state: "Madhya Pradesh", model: "city1", place: "the city" },
  { id: "bhopal", name: "Bhopal", hi: "भोपाल", state: "Madhya Pradesh", model: "city3", place: "the city" },
  { id: "indore", name: "Indore", hi: "इंदौर", state: "Madhya Pradesh", model: "city2", place: "the city" },
  { id: "surat", name: "Surat", hi: "सूरत", local: "સુરત", script: "gujarati", state: "Gujarat", model: "city2", place: "the city" },
  { id: "nashik", name: "Nashik", hi: "नासिक", local: "नाशिक", script: "devanagari", state: "Maharashtra", model: "city3", place: "the city" },
  { id: "raipur", name: "Raipur", hi: "रायपुर", state: "Chhattisgarh", model: "city1", place: "the city" },
  { id: "vijayawada", name: "Vijayawada", hi: "विजयवाड़ा", local: "విజయవాడ", script: "telugu", state: "Andhra Pradesh", model: "city3", place: "the city" },
  { id: "mysuru", name: "Mysuru", hi: "मैसूरु", local: "ಮೈಸೂರು", script: "kannada", state: "Karnataka", model: "city1", place: "the city" },
  { id: "siliguri", name: "Siliguri", hi: "सिलीगुड़ी", local: "শিলিগুড়ি", script: "bangla", state: "West Bengal", model: "city3", place: "the city" },
];

export const byId = (id: string) => CITIES.find((c) => c.id === id);
