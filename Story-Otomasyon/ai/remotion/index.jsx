import React from "react";
import { AbsoluteFill, Composition, registerRoot, Video, staticFile, useCurrentFrame, interpolate } from "remotion";

function Reel({ file = "", title = "DR. KORD", subtitle = "", accent = "#D6B77D" }) {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 15, 75, 100], [0, 1, 1, 0], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#151918", color: "#fff", fontFamily: "Arial" }}>
      {file && <Video src={staticFile(file)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #0000 40%, #0009 100%)" }} />
      <div style={{ position: "absolute", bottom: 220, left: 80, right: 80, opacity }}>
        <div style={{ width: 90, height: 3, backgroundColor: accent, marginBottom: 30 }} />
        <div style={{ fontSize: 64, fontWeight: 600, letterSpacing: 4 }}>{title}</div>
        {subtitle && <div style={{ fontSize: 32, marginTop: 16 }}>{subtitle}</div>}
      </div>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="ClinicReel" component={Reel} durationInFrames={360} fps={30} width={1080} height={1920} defaultProps={{file:"", title:"DR. KORD", subtitle:""}} />
));
