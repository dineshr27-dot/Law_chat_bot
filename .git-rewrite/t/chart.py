import matplotlib.pyplot as plt

# =====================================
# PIE CHART - Legal Query Distribution
# =====================================
labels = ['IPC', 'Traffic Law', 'Cyber Law', 'NDPS', 'Other']
sizes = [40, 20, 15, 10, 15]

plt.figure(figsize=(6, 6))
plt.pie(
    sizes,
    labels=labels,
    autopct='%1.1f%%',
    startangle=90
)
plt.title("Legal Query Distribution")
plt.savefig("pie_chart.png", dpi=300)
plt.close()


# =====================================
# BAR CHART - Model Accuracy Comparison
# =====================================
models = ['Basic Bot', 'RAG Model', 'Improved RAG']
accuracy = [72, 89, 95]

plt.figure(figsize=(7, 5))
plt.bar(models, accuracy)
plt.title("Model Accuracy Comparison")
plt.xlabel("Model")
plt.ylabel("Accuracy (%)")
plt.savefig("bar_chart.png", dpi=300)
plt.close()


# =====================================
# LINE CHART - Accuracy Improvement
# =====================================
versions = ['V1', 'V2', 'V3', 'Final']
scores = [70, 82, 91, 95]

plt.figure(figsize=(7, 5))
plt.plot(
    versions,
    scores,
    marker='o',
    linewidth=2
)
plt.title("Accuracy Improvement Over Versions")
plt.xlabel("Version")
plt.ylabel("Accuracy (%)")
plt.grid(True)
plt.savefig("line_chart.png", dpi=300)
plt.close()


print("✅ All charts created successfully!")
print("Saved Files:")
print("1. pie_chart.png")
print("2. bar_chart.png")
print("3. line_chart.png")