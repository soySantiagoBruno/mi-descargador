function downloadClip() {
    const url = document.getElementById("url").value;
    const start = document.getElementById("start").value;
    const end = document.getElementById("end").value;

    fetch("http://localhost:5000/download", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url, start, end })
    })
    .then(res => {
        if (!res.ok) {
            alert("Error al descargar el clip.");
            return;
        }
        return res.blob();
    })
    .then(blob => {
        const link = document.createElement("a");
        link.href = window.URL.createObjectURL(blob);
        link.download = "clip.mp4";
        link.click();
    })
    .catch(err => alert("Error: " + err));
}
