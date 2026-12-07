// Show the metric or imperial inputs, depending on the selected units.
// Hidden inputs are disabled so the browser skips them when submitting.
document.querySelectorAll('input[name="units"]').forEach(function (radio) {
  radio.addEventListener("change", function () {
    document.querySelectorAll(".group").forEach(function (group) {
      var active = group.dataset.units === radio.value;
      group.hidden = !active;
      group.querySelectorAll("input").forEach(function (input) {
        input.disabled = !active;
      });
    });
  });
});
