/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        bg0: "#0A0D12",
        bg1: "#10151D",
        bg2: "#171E29",
        bg3: "#1F2837",
        line: "#2A3446",
        "text-hi": "#EAF0F8",
        "text-mid": "#A9B5C6",
        "text-lo": "#7A889D",
        reality: "#FFA73B",
        twin: "#35D6E6",
        alert: "#FF6A3D",
        agent: "#A99BFF",
        baseline: "#8FA3BF",
        good: "#4ADE80",
        // Vehicle class colors
        vcar: "#56B4E9",
        vmotorcycle: "#F0E442",
        vauto: "#CC79A7",
        vbus: "#009E73",
        vtruck: "#E69F00",
      },
      fontFamily: {
        sans: ["system-ui", "-apple-system", "sans-serif"],
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
    },
  },
  plugins: [],
};
