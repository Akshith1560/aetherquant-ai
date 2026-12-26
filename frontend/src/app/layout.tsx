import Offline from "../components/Offline";
import "./style.css";
export const metadata = {
	title: "AetherQuant AI · Market overview",
	description:
		"Explore historical prices, compare periods and learn how to interpret market data.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
	return (
		<html lang="en">
			<body>
				{children}
				<Offline />
			</body>
		</html>
	);
}
