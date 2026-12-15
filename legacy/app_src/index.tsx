import { Composition, registerRoot } from "remotion";
import { Main } from "./Main";
import T from "./timeline.json";
const Root = () => (<Composition id="CSE" component={Main} width={1080} height={1920} fps={30} durationInFrames={Math.ceil(T.total * 30)} />);
registerRoot(Root);
