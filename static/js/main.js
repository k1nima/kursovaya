document.addEventListener("DOMContentLoaded", () => {
    const serviceRadios = document.querySelectorAll('input[name="service_id"]');
    const carTypeSelect = document.getElementById("carType");
    const dateInput = document.getElementById("bookingDate");
    const timeSelect = document.getElementById("bookingTime");

    function updateSummary() {
        const selectedRadio = document.querySelector('input[name="service_id"]:checked');
        if (!selectedRadio || !carTypeSelect) return;

        const basePrice = parseInt(selectedRadio.dataset.price || "0", 10);
        const serviceName = selectedRadio.dataset.name || "";
        const selectedOption = carTypeSelect.options[carTypeSelect.selectedIndex];
        const extraPrice = parseInt(selectedOption.dataset.extra || "0", 10);

        document.getElementById("sumService").textContent = serviceName;
        document.getElementById("sumCar").textContent = selectedOption.value;
        document.getElementById("sumDateTime").textContent = `${dateInput.value} о ${timeSelect.value}`;
        document.getElementById("sumTotal").textContent = `${basePrice + extraPrice} грн`;
    }

    serviceRadios.forEach((r) => r.addEventListener("change", updateSummary));
    if (carTypeSelect) carTypeSelect.addEventListener("change", updateSummary);
    if (dateInput) dateInput.addEventListener("change", updateSummary);
    if (timeSelect) timeSelect.addEventListener("change", updateSummary);
    updateSummary();
});
