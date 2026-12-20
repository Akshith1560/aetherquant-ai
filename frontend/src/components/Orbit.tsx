"use client";
import { Canvas, useFrame } from "@react-three/fiber";
import { useRef } from "react";
import type { Group } from "three";
function Sculpture() {
	const ref = useRef<Group>(null);
	useFrame(({ pointer }, dt) => {
		const g = ref.current;
		if (!g) return;
		const t = 1 - Math.exp(-dt * 4);
		g.rotation.y += (pointer.x * 0.7 - g.rotation.y) * t;
		g.rotation.x += (pointer.y * 0.55 - g.rotation.x) * t;
		g.rotation.z += Math.min(dt, 0.05) * 0.09;
	});
	return (
		<group ref={ref} rotation={[0, 0, 0.35]}>
			{Array.from({ length: 30 }, (_, i) => (
				<mesh
					key={String(i / 30)}
					rotation={[0, i * 0.047, 0.2]}
					scale={[1.6, 1, 1]}
				>
					<torusGeometry args={[1, 0.012, 8, 96]} />
					<meshStandardMaterial
						color={i < 16 ? "#72f4ff" : "#907bff"}
						roughness={0.18}
						metalness={0.35}
					/>
				</mesh>
			))}
		</group>
	);
}
export default function Orbit() {
	return (
		<Canvas dpr={1} camera={{ position: [0, 0, 5], fov: 32 }}>
			<ambientLight intensity={1.5} />
			<directionalLight position={[3, 2, 4]} intensity={4} />
			<Sculpture />
		</Canvas>
	);
}
