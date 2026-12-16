import React from "react";
import { Composition, registerRoot } from "remotion";
import { OpsV2 } from "./V2";
import V1 from "./v2_video1_briefing.json";
const Root = () => (<Composition id="OPSV2" component={OpsV2 as any} width={1080} height={1920} fps={(V1 as any).fps} durationInFrames={Math.ceil((V1 as any).total * (V1 as any).fps)} defaultProps={V1 as any}
  calculateMetadata={({ props }: any) => ({ fps: props.fps, durationInFrames: Math.ceil(props.total * props.fps) })} />);
registerRoot(Root);
