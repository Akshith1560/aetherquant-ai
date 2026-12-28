import "./style.css";
export const metadata = {
	title: "AetherQuant AI · A clearer view of the market",
	description:
		"Explore historical prices, compare market periods and learn how to interpret daily data. For education only; not financial advice.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
	return (
		<html lang="en" style={{ backgroundColor: "#000000" }}>
			<body>{children}</body>
		</html>
	);
}
