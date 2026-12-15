import React from "react";
import { Composition, registerRoot } from "remotion";
import { Draft } from "./Draft";
import V1 from "./video1_briefing_draft.json";
const Root = () => (<Composition id="DRAFT" component={Draft as any} width={1080} height={1920} fps={30} durationInFrames={Math.ceil(V1.total * 30)} defaultProps={V1 as any}
  calculateMetadata={({ props }: any) => ({ durationInFrames: Math.ceil(props.total * 30) })} />);
registerRoot(Root);
