import type { MetadataRoute } from "next";
export default function manifest(): MetadataRoute.Manifest {
	return {
		name: "AetherQuant AI",
		short_name: "AetherQuant",
		description: "Historical data and interactive market literacy lessons",
		start_url: "/",
		display: "standalone",
		background_color: "#070e1d",
		theme_color: "#070e1d",
		icons: [192, 512].map((n) => ({
			src: "/icons/orbit-" + n + ".png",
			type: "image/png",
			sizes: n + "x" + n,
		})),
	};
}
