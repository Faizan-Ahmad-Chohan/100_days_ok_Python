import tkinter as tk
from tkinter import messagebox
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

# ==========================================
# 1. TRAINING DATA & MODEL SETUP
# ==========================================
connotations = [
    # --- GOOD CONNOTATIONS (Label: 1) ---
    'hy, am good',
    'it is a good day',
    'i love you',
    'he teaches good',
    'have a wonderful time',
    'you did an amazing job',
    'i really appreciate your help',
    'that is a brilliant idea',
    'she has a beautiful soul',
    'thank you for being so kind',
    'the weather is absolutely perfect today',
    'i am so proud of your achievement',
    'you bring joy to everyone around you',
    'this food tastes absolutely delicious',
    'we had a very successful meeting',
    'he is a truly loyal friend',
    'your future looks incredibly bright',
    'it is always a pleasure working with you',
    'she gave me a very warm welcome',
    'that is a highly creative approach',
    'i feel completely safe and secure here',
    'you have a very generous heart',
    'everything is going according to plan',
    'we shared a deeply peaceful moment',
    'his dedication to the team is inspiring',
    'that is an exceptionally elegant design',
    'i am completely satisfied with the results',
    'you always find a way to make me smile',
    'she handled the situation with pure grace',
    'this is a highly reliable product',
    'we made some fantastic progress today',
    'he spoke with complete confidence',
    'your positive energy is totally contagious',
    'it was a remarkably smooth transition',
    'i highly recommend this excellent service',
    'she is a genuinely honest person',
    'that was a profoundly moving performance',
    'you are a true asset to this company',
    'the atmosphere here is incredibly cozy',
    'we achieved our ultimate goal ahead of schedule',
    'he offers incredibly wise advice',
    'your support means the absolute world to me',
    'that was a beautifully written story',
    'she is an exceptionally talented artist',
    'i feel completely refreshed and energized',
    'the team showed great sportsmanship',
    'you have an incredibly bright smile',
    'it was a very thoughtful gesture',
    'they built a highly prosperous business',
    'i am looking forward to our bright future',

    # --- BAD CONNOTATIONS (Label: 0) ---
    'how the hell!',
    'how dare you',
    'i hate you',1``
    'you are a lier',
    'fuck you',
    'i am extremely disappointed in your behavior',
    'stop making such pathetic excuses',
    'everything you just said is a total mess',
    'you completely ruined my day',
    'get out of my sight right now',
    'this is an absolutely horrific situation',
    'he is a thoroughly untrustworthy individual',
    'your attitude is completely unacceptable',
    'i cannot tolerate this blatant disrespect',
    'this project turned out to be a massive failure',
    'she gave me a freezing cold stare',
    'stop spreading those malicious rumors',
    'this food is completely repulsive',
    'you are wasting my valuable time',
    'he has a dangerously toxic personality',
    'the entire system is thoroughly corrupt',
    'it was a painfully awkward conversation',
    'this room smells absolutely disgusting',
    'i am sick and tired of your constant complaining',
    'that was a remarkably foolish mistake',
    'you are being incredibly selfish right now',
    'the service here is utterly dynamic and terrible',
    'he always acts in a highly arrogant manner',
    'this place feels extremely creepy and unsafe',
    'your reckless actions caused a lot of damage',
    'i feel completely hopeless about this situation',
    'she gave me an incredibly deceptive answer',
    'stop being so incredibly lazy today',
    'that was an utterly useless piece of equipment',
    'he is nothing but a cruel bully',
    'this whole plan is a complete nightmare',
    'you are acting like a total coward',
    'i am completely overwhelmed by this chaos',
    'their performance was shockingly sloppy',
    'he broke his promise in a very deceitful way',
    'this contract is a total rip-off',
    'she treated the staff with utter contempt',
    'stop bothering me with your nonsense',
    'the entire house looks completely decrepit',
    'you are blowing this way out of proportion',
    'he has a very sinister motive behind this',
    'the product was incredibly cheap and flimsy',
    'i am filled with nothing but pure regret',
    'they made a terribly messy environment',
    'this is the absolute worst outcome possible'
]

labels = [1] * 50 + [0] * 50

# Train the model
model = make_pipeline(TfidfVectorizer(), LogisticRegression())
model.fit(connotations, labels)

# ==========================================
# 2. UI FUNCTIONS
# ==========================================
def analyze_sentence(event=None):
    sentence = text_input.get("1.0", tk.END).strip()
    
    if not sentence:
        messagebox.showwarning("Empty Input", "Please enter a sentence to analyze.")
        return

    # Get prediction and probability confidence
    prediction = model.predict([sentence])[0]
    probabilities = model.predict_proba([sentence])[0]
    confidence = probabilities[prediction] * 100

    if prediction == 1:
        result_label.config(text="Good Connotation", fg="#15803d") # Green
        result_frame.config(bg="#dcfce7", highlightbackground="#86efac")
        confidence_label.config(text=f"Confidence: {confidence:.1f}%", bg="#dcfce7", fg="#166534")
    else:
        result_label.config(text="Bad Connotation", fg="#b91c1c") # Red
        result_frame.config(bg="#fee2e2", highlightbackground="#fca5a5")
        confidence_label.config(text=f"Confidence: {confidence:.1f}%", bg="#fee2e2", fg="#991b1b")

def clear_text():
    text_input.delete("1.0", tk.END)
    result_label.config(text="Waiting for input...", fg="#64748b")
    result_frame.config(bg="#f1f5f9", highlightbackground="#cbd5e1")
    confidence_label.config(text="", bg="#f1f5f9")
    text_input.focus()

# ==========================================
# 3. TKINTER GUI LAYOUT
# ==========================================
root = tk.Tk()
root.title("NLP Connotation Analyzer")
root.geometry("520x420")
root.configure(bg="#ffffff")
root.resizable(False, False)

# Header
header_label = tk.Label(
    root, 
    text="AI Connotation Analyzer", 
    font=("Segoe UI", 18, "bold"), 
    bg="#ffffff", 
    fg="#0f172a"
)
header_label.pack(pady=(25, 5))

sub_label = tk.Label(
    root, 
    text="Enter a sentence below to detect if it has a good or bad connotation.", 
    font=("Segoe UI", 10), 
    bg="#ffffff", 
    fg="#64748b"
)
sub_label.pack(pady=(0, 20))

# Input Box
input_frame = tk.Frame(root, bg="#ffffff")
input_frame.pack(padx=30, fill="x")

text_input = tk.Text(
    input_frame, 
    height=4, 
    font=("Segoe UI", 11), 
    bd=1, 
    relief="solid", 
    padx=10, 
    pady=10,
    wrap="word"
)
text_input.pack(fill="x")
text_input.focus()

# Bind Enter key to analyze (Shift+Enter allows a new line)
text_input.bind("<Return>", lambda e: (analyze_sentence(), "break")[1])

# Buttons Frame
btn_frame = tk.Frame(root, bg="#ffffff")
btn_frame.pack(pady=15)

analyze_btn = tk.Button(
    btn_frame, 
    text="Analyze Sentence", 
    font=("Segoe UI", 10, "bold"), 
    bg="#2563eb", 
    fg="#ffffff", 
    activebackground="#1d4ed8", 
    activeforeground="#ffffff",
    relief="flat", 
    padx=20, 
    pady=8, 
    cursor="hand2",
    command=analyze_sentence
)
analyze_btn.pack(side="left", padx=8)

clear_btn = tk.Button(
    btn_frame, 
    text="Clear", 
    font=("Segoe UI", 10), 
    bg="#e2e8f0", 
    fg="#334155", 
    activebackground="#cbd5e1", 
    relief="flat", 
    padx=20, 
    pady=8, 
    cursor="hand2",
    command=clear_text
)
clear_btn.pack(side="left", padx=8)

# Result Display Card
result_frame = tk.Frame(
    root, 
    bg="#f1f5f9", 
    highlightthickness=1, 
    highlightbackground="#cbd5e1", 
    pady=20
)
result_frame.pack(padx=30, pady=10, fill="x")

result_label = tk.Label(
    result_frame, 
    text="Waiting for input...", 
    font=("Segoe UI", 14, "bold"), 
    bg="#f1f5f9", 
    fg="#64748b"
)
result_label.pack()

confidence_label = tk.Label(
    result_frame, 
    text="", 
    font=("Segoe UI", 9), 
    bg="#f1f5f9", 
    fg="#64748b"
)
confidence_label.pack(pady=(4, 0))

# Run the application
root.mainloop()
