package com.civilcraft.mobs.boss.file;

import static com.civilcraft.mobs.boss.file.BossFile.line;

import java.util.List;

/** Boss files for the keepers of the E and F copies. */
final class CopyFilesD {
	private CopyFilesD() {
	}

	static List<BossFile> all() {
		return List.of(underTheBed(), spyhole(), seafront(), flashbulb(), numbered(), insideTheBone(), idle(), testCard(), finalOrder(), lamplit(), nightlight(), lookingIn(), drip(), smilePlease(), clicker(), repotted(), fallenOff(), closedown(), undersigned(), unlit());
	}

	private static BossFile underTheBed() {
		return BossFile.of(BossFiles.copyId("e1"), "The Look Under",
			"A face the size of a hill lying on its cheek in a gap in the skirting. It holds a torch and nobody has seen it blink.",
			line("The Beam", "Seven torch lines fan out from the face and light one after another", "Stand well out between two lines. A line drags you to the face"),
			line("Put Away", "A pale circle is marked under each of you", "Walk out of your circle or be thrown to the face and slowed"),
			line("The Look", "A huge pale circle fills the floor and a low note sounds", "Put a marble or something solid between you and the eye"),
			line("Fingers", "Five circles land in a ring round one of you", "Stay still in the middle and let them land round you"),
			line("Draught", "A lane runs from the face to each of you", "Step to the side of your lane"),
			line("The Hand", "Under 60 percent five wide lanes and a circle at the face", "Stand far out between two fingers and away from the palm"));
	}

	private static BossFile spyhole() {
		return BossFile.of(BossFiles.copyId("e2"), "The Visitor",
			"A figure on the doorstep in a long coat and a hat with a door chain across its chest. Nobody has seen it walk.",
			line("Closing In", "Look away and it is nearer. A hit from close by does almost nothing", "Keep it watched and hit it from 18 blocks or more with a bow or staff"),
			line("Three Knocks", "Three rings go out from one of you one after another", "Leave the middle first and step back in once it has gone off"),
			line("Nearer and Door Chain", "A circle beside whoever is farthest or a lane from the boss", "Step out of the circle or the lane. It goes back to the door after"),
			line("Peep", "A circle under each of you that is wider the closer you stand", "Stand back and step out of your circle"),
			line("Wide Angle", "A wide circle fills the middle of the floor", "Stay near the edge of the room"),
			line("Come In", "Under 60 percent five circles round and under one of you", "Walk out between two of the outer circles"));
	}

	private static BossFile seafront() {
		return BossFile.of(BossFiles.copyId("e3"), "The Lifeguard",
			"He sits in the high chair at the end of the pier and has done since before the pier. The crew asked what he watched for. He blew the whistle.",
			line("Whistle", "A high note and a pale circle under each of you", "Step out of it. If you are lifted drift clear of the dark circle below"),
			line("Undertow", "A huge dark circle round the chair and then a red one at the chair", "Stand far out or run clear of the red circle once you are dragged in"),
			line("Ring Buoys", "Five circles round one of you and one under them", "Walk out between two of the outer circles"),
			line("Red Flag", "Three red lanes fan out from the chair", "Stand in the gap between two lanes"),
			line("Last Orders", "Under 60 percent three pale rings go out one after another", "Stand in the dry gap between two rings"),
			line("Bathers and Sitters", "Two Bathers come at 60 percent and two Sitters at 30 percent", "Kill the Bathers first and keep clear of the Sitters"));
	}

	private static BossFile flashbulb() {
		return BossFile.of(BossFiles.copyId("e4"), "Red Eye",
			"The red glow of every eye in the copy gathered into one. It hangs at the point the flash comes from.",
			line("Flash", "Four black posts rise with dark lanes behind them and a rising whine", "Stand in the dark lane behind a post until the flash"),
			line("Look Away", "A bell and a red circle round the eye", "Turn your back on it before the circle fills"),
			line("Turn Over", "White rings are drawn over the black rings of the floor", "Stand on a ring that is white now or far out from the middle"),
			line("Red Spots", "Four red circles round one of you and one under them", "Walk out between two of the outer circles"),
			line("Red Line", "A red lane runs from the eye to one of you", "Step off the lane"),
			line("Second Exposure", "Under 60 percent the posts rise again with a shorter whine", "Get behind a post faster than before"));
	}

	private static BossFile numbered() {
		return BossFile.of(BossFiles.copyId("e5"), "Not on the List",
			"A figure like a person but a little too pale with a third arm on its back and nothing on its face. It stands wherever you were about to count.",
			line("Recount", "A circle under each of you and its twin across the boss", "Leave your circle and keep out of its twin"),
			line("Roll Call", "Eight circles round the boss go off in turn and then one in the middle", "Stay outside the ring of circles"),
			line("Five Bar Gate", "Four long bars then a red stroke across them light one after another", "Stand between two bars and step off the stroke"),
			line("Notch and Strike Through", "Circles round and under one of you or a red lane to them", "Walk out of the circles. Step off the lane"),
			line("Carry the One", "Under 60 percent a ring goes out and then a wider one", "Stand in the gap between them or well outside the second"),
			line("The Extras", "One more of everybody at 60 percent and two Spares at 30 percent", "Kill them first and step off the circles they mark"));
	}

	private static BossFile insideTheBone() {
		return BossFile.of(BossFiles.copyId("e6"), "The Callus",
			"A hard lump of bone grown over an old break round the doorway. It is the size of a hill and it sets whatever it touches.",
			line("Knit", "A white circle forms under each of you one after another", "Step out of your circle or be set in place and cut"),
			line("Grow Over", "Three pale rings go out across the floor one after another", "Stand in a gap between two bands"),
			line("Splint", "Two pale lanes cross under one of you, the second a moment later", "Leave both lanes and never stand where they cross"),
			line("Osteon", "Five circles round the lump and one under one of you", "Step out of yours and keep clear of the circles round the lump"),
			line("Strut", "A pale lane runs from the lump to one of you", "Step sideways out of the lane"),
			line("Stay Set", "Under 60 percent a red circle under each of you and a heartbeat", "Keep walking. Whoever is still where they stood is hit and slowed"));
	}

	private static BossFile idle() {
		return BossFile.of(BossFiles.copyId("e7"), "The Dead Man's Handle",
			"The control that stops a machine when the driver lets go. Nobody holds it so the biggest machine on the works never stops.",
			line("Bucket Chain", "Six circles light in a line toward one of you one after another", "Step sideways out of the line"),
			line("Shift Bell", "Two rings go out one after the other", "Stand in the gap. Then hit it hard while it stands still"),
			line("Belt and Spoil", "Two lanes either side of you or circles round and under you", "Stay between the lanes. Run well clear of the circles at once"),
			line("Slew and Runaway", "Under 60 percent four lines turn through it or one lane at you", "Keep out of each line. Step off the lane before it charges"),
			line("The Handle", "Blows do a third of their damage. A lever sticks out of its back", "Crouch by the lever to slow and drain it. Two holders drain it twice as fast"));
	}

	private static BossFile testCard() {
		return BossFile.of(BossFiles.copyId("e8"), "Continuity",
			"The one who speaks between programmes. It sits at a desk under the lights smiling and its mouth moves with no sound.",
			line("Colour Bars", "The tone stops and five of seven bars light across the floor", "Stand in one of the two bars left dark"),
			line("Please Stand By", "The tone stops and a small white circle forms under each of you", "Stay inside your circle until the tone comes back"),
			line("Slide", "The tone stops and one bar lights then the next then the first again", "Stand two bars away from the first"),
			line("The Ring", "Under 60 percent a ring at the edge and then a circle in the middle", "Stand in the gap between the two"),
			line("Seating Plan", "Under 30 percent a grid of circles lights in two colours", "Stand between the circles. Pink goes off first and blue after"),
			line("Over To Somebody Else", "Two Fringes come at 60 percent and three Sitters at 30 percent", "Kill the helpers as they come"));
	}

	private static BossFile finalOrder() {
		return BossFile.of(BossFiles.copyId("e9"), "The Last Signature",
			"The signing of the order standing up. A long figure of ink and paper with a pen for a hand and a stamp in its chest. Everything it does is final.",
			line("Stamp", "Red circles round one of you and one under them", "Walk out between two of the outer circles"),
			line("Underline", "A long dark lane runs from it to one of you", "Step sideways out of the lane"),
			line("Tape Across", "Three yellow lanes cross the room one after another", "Stand in a gap between strips or be slowed to a crawl"),
			line("Hold Still", "A red circle forms under each of you", "Leave it early. Anyone still on it is stuck in place"),
			line("Crease", "Under 60 percent two dark lines at right angles one after the other", "Stand clear of both lines"),
			line("Read Aloud", "Under 60 percent a bell and a huge ring with a circle at its feet", "Stand in the narrow band between the two"));
	}

	private static BossFile lamplit() {
		return BossFile.of(BossFiles.copyId("e10"), "The Moth",
			"Huge, soft and pale. It comes to the brightest light in the room and beats it out and the ground under that light goes with it.",
			line("Beat Out", "An amber circle under whoever carries the brightest light", "Get out with your light. The floor drops away inside it"),
			line("Scale Storm", "Three pale rings go out from its body one after another", "Stand in a gap between rings. The dust cuts and blinds"),
			line("Flutter", "Four circles round one of you and one under them", "Walk out between two of the outer circles"),
			line("Draw In", "An amber lane runs from the Moth to one of you", "Leave the lane sideways"),
			line("Blackout", "Under 60 percent every lamp and carried light goes out", "Step off the dark circle that lands under each of you in turn"),
			line("Small Pale Things", "Three Oil Moths come at 60 percent and two Snuffers at 30 percent", "Kill the moths first"));
	}

	private static BossFile nightlight() {
		return BossFile.of(BossFiles.copyId("f1"), "The Coat on the Door",
			"A coat left on the back of a bedroom door that stands in the dark as a person. Lit, it hangs still and can be hurt. Dark, it walks and nothing touches it.",
			line("Sleeve", "A grey lane runs from it toward you", "Step out of the lane sideways"),
			line("Draught", "A grey ring from five to twenty blocks out and a low hum", "Stand close in or past the ring, then light a new lamp"),
			line("Hang Up", "A circle under whoever is farthest away and a chain clinks", "Walk out of it or be thrown back to the hook"),
			line("Pockets", "Circles round you and one under your feet", "Leave your circle for a gap between the others"),
			line("Walk Through", "Only in the dark. A grey lane runs from it and it ends at the far end", "Leave the lane sideways and light a lamp where it stops"),
			line("Overcoat", "Under 60 percent a wide grey ring round it and a bell. Lamps go out", "Stand within a few blocks of it, then light lamps again"));
	}

	private static BossFile lookingIn() {
		return BossFile.of(BossFiles.copyId("f2"), "The Blink",
			"The lid of the eye at the other side of the spyhole, living round the doorway. While it is shut nothing hurts it. Just after it opens it is raw.",
			line("Blink", "The lid lifts with a creak and shuts. You go blind and are moved", "Leave the dark circles as you see again, then hit it while it is raw"),
			line("Lash", "Dark circles round you and one under your feet", "Step out of every circle"),
			line("Lid Line", "Two pink lanes run from it either side of you", "Stay in the gap between them"),
			line("Tear Rolls", "Six pale blue lanes go off one after another", "Step into a lane that has already gone"),
			line("Stare", "A wide pale circle under you, then another where you ran to", "Leave the first and keep moving out of the second"),
			line("Rivers In", "Under 60 percent a ring round the lid, then everyone is hauled in", "Stand well back, then run out of the circle round the lid"));
	}

	private static BossFile drip() {
		return BossFile.of(BossFiles.copyId("f3"), "What It Lands In",
			"The flat dark surface the drop has been falling toward, come down over the doorway with a jet of water standing up to meet it. It comes lower every phase.",
			line("Ripples", "Five bands of water go out from the jet one after another", "Stand right at the jet or in a thin gap between bands"),
			line("Rain", "Circles round you and one under your feet", "Leave your circle before it fills"),
			line("Surface Tension", "A dark circle at the foot of the jet and a whirlpool sound", "Be outside it when it lands. You are pulled in either way"),
			line("Fall Line", "Two long lanes from the jet either side of you", "Stay in the gap between them"),
			line("Crown", "Under 60 percent ten circles ring the jet and go off in turn", "Stand inside the crown, outside it or between two circles"),
			line("Landing", "Under 12 percent the surface comes down. A huge ring and a bell", "Stand at the foot of the jet. The floor tears under everyone after"));
	}

	private static BossFile smilePlease() {
		return BossFile.of(BossFiles.copyId("f4"), "The Back Row",
			"The tall ones who stand behind every group with their faces just out of focus. They hold still and take more while the lens is on them.",
			line("Step Closer", "A pale circle where it will land. It grows with every step", "Run out of the circle before it lands"),
			line("Hold It", "A white circle under each of you and a hi-hat note", "Stay still on your mark until it flashes"),
			line("The Lens", "A beam of light sweeps round. On the row it stills them", "Crouch to turn it onto the row, then hit hard. They blink after a while"),
			line("Rows and Group Shot", "Six circles ring the row or a white lane runs through you", "Stay clear of the ring. Step off the lane"),
			line("Lovely", "Under 60 percent the beam stops and a white lane lies along it", "Stand in the lane or at the very middle of the room"),
			line("Faces Come Into Focus", "Two Smilers at 60 percent and two Blurs at 30", "Kill them fast and keep the lens on the row"));
	}

	private static BossFile clicker() {
		return BossFile.of(BossFiles.copyId("f5"), "The Thumb",
			"A thumb the size of a cloud that comes down onto a button the size of a room. Everything under it is pressed too and nobody has seen the hand.",
			line("Press", "A grey circle under you, then the thumb comes down", "Walk out and brace. The floor slides a notch"),
			line("Count", "Four circles in a line toward you. The last is wide and gold", "Step out of the line sideways"),
			line("Click", "A pale circle under every person at once", "Step out of your circle"),
			line("Tens Over", "Three wide gold lanes go off in turn. One lane is left clear", "Stand in the clear lane"),
			line("Notch", "A wide ring all round it with a clear middle", "Stand close in, then expect the floor to shove you"),
			line("Rollover", "Under 60 percent the floor rolls over in strips from one side", "Step into a strip that has already gone"));
	}

	private static BossFile repotted() {
		return BossFile.of(BossFiles.copyId("f6"), "The Root Ball",
			"The packed roots lifted out of the biggest pot, still the shape of the pot, walking on its roots. It wants a bigger pot and digs one.",
			line("Dig In", "A circle under you that is wider with every dig", "Leave at once. Late digs are too wide to outrun, so heal for them"),
			line("Squeeze", "Three rings close in on it one after another", "Stand in a gap between rings or right at its roots"),
			line("Roots", "Two pale lanes, one straight at you and one beside it", "Step out to the side away from the second"),
			line("Sherds", "Circles round you and one under your feet", "Leave your circle for a gap between the others"),
			line("Seeds", "Under 60 percent a small circle under each of you, twice on one spot", "Step off your spot and do not go back"),
			line("Sit Down", "Under 60 percent a circle fills its middle, then a ring round that", "Stay over sixteen blocks out or step in once the middle has gone"));
	}

	private static BossFile fallenOff() {
		return BossFile.of(BossFiles.copyId("f7"), "The Assembly",
			"The machine every part in the copy is trying to be, never finished. The more parts it has the less your hits count.",
			line("Take Up", "Four lanes run in from the rim to its feet", "Stand between them. It has two more parts when they land"),
			line("Quarter Turn", "A cross of four lines, then a second cross between its arms", "Stand between two arms, then step onto a line that has gone"),
			line("Loose Nuts", "Circles round you and one under your feet", "Leave your circle for a gap between the others"),
			line("Girder Fall", "Two long lanes from it either side of you", "Stay in the gap between them"),
			line("Drop Everything", "Under 60 percent a wide ring round it with a gap at its feet", "Stand at its feet, then hit it while it stands bare and stunned"),
			line("Parts", "It takes a part every few seconds and each one dulls your hits", "Keep hitting. Every hundredth of its health knocks one loose"));
	}

	private static BossFile closedown() {
		return BossFile.of(BossFiles.copyId("f8"), "The Last Viewer",
			"Kept in the front room, in the one armchair left, facing the dot. It does not want the dot blocked.",
			line("Turn Up", "Three dark rings go out from the chair one after another", "Stand in a gap between rings or right by the chair"),
			line("Scan Line", "Six white lanes cross the room one after another", "Stand in a gap between two lanes"),
			line("Freeze Frame", "A circle under each of you and four more round one of you", "Leave your circle before they all flash"),
			line("Colour Bars", "Seven coloured bars on the dot's side, fired near to far", "Stand behind the chair or in a bar that has fired"),
			line("Get Up", "Stand between it and the dot and it turns its head. Three rings", "Leave the rings. It takes more on its feet for fourteen seconds"),
			line("Dim", "Under 60 percent a wide dark ring round the chair", "Stand within six blocks of the chair"));
	}

	private static BossFile undersigned() {
		return BossFile.of(BossFiles.copyId("f9"), "No Further Action",
			"The full stop at the end of the signature. It was never moved and nobody has asked it to be.",
			line("Roll", "A dark lane runs from it toward you and it rolls down it", "Cross the lane early and stay off it until the second strike"),
			line("Initial", "Eight circles go off one after another in a loop round it", "Stand inside or outside the loop, or follow behind the marks"),
			line("Read Out", "Each of you is marked in turn and the spot is marked again", "Step off your spot and do not go back"),
			line("Full Stop", "Circles round you and one under your feet", "Leave your circle for a gap between the others"),
			line("Strike Through", "Two long lanes cross over you in an X", "Get out of the middle of the X"),
			line("Margin", "Under 60 percent a ring covers all but the middle of the room", "Be within twelve blocks of the middle when it lands"));
	}

	private static BossFile unlit() {
		return BossFile.of(BossFiles.copyId("f10"), "Someone Picks Up",
			"The one on the other end of the line at the doorway. A handset and a cord and a sound with a shape. The shape is only drawn when it speaks.",
			line("Hello?", "Three rings go out from the handset, each with a higher bell", "Stand right by it or in a thin gap between rings"),
			line("Crossed Line", "A circle on you and one on the far side, with a bell from there", "Leave your own circle and keep off the far one"),
			line("Please Hold", "Eight circles ring the handset and go off to eight notes", "Stay close under the handset or well outside the ring"),
			line("Static", "Circles round you and one under your feet", "Leave your circle for a gap between the others"),
			line("Line Noise", "A lane straight at you and one across the handset", "Step off both lanes"),
			line("Dead Air", "Under 60 percent each of you is marked twice in the same spot", "Leave your mark before the first goes off and stay off it"));
	}
}
