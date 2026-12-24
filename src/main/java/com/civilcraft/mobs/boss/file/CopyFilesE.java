package com.civilcraft.mobs.boss.file;

import static com.civilcraft.mobs.boss.file.BossFile.line;

import java.util.List;

/** Boss files for the keepers of the history copies, lines 11 and 12, and of G2. */
final class CopyFilesE {
	private CopyFilesE() {
	}

	static List<BossFile> all() {
		return List.of(longestDay(), colosseum(), launch(), valhalla(), gardens(), voyage(), dayBefore(), library(), greatfire(), ranks(), pyramid(), crossing(), firstFlight());
	}

	private static BossFile longestDay() {
		return BossFile.of(BossFiles.copyId("a11"), "The Late Shadow",
			"The shadow of the tallest arch with nowhere to go. The sun has not moved and neither can it. It walks a ring the wrong way round.",
			line("Lying Down", "It takes little harm on its feet and hurries away from a lamp or a torch", "Drive it to the pale slab on the west side. It lies down for ten seconds"),
			line("Cold Dew", "A pale blue ring is marked under each of you", "Step out of your ring"),
			line("Stretch", "A dark lane runs from it to whoever it faces", "Step to the side of the lane"),
			line("Noon Fold", "A dark ring is drawn round its feet and it folds in on itself", "Stand right against it or well outside the ring"),
			line("Lengthen", "Gold lanes fall from the east one after another", "Stand between two of them"),
			line("Dusk", "Under half its health the floor turns gold except for one round patch", "Get into the patch"));
	}

	private static BossFile colosseum() {
		return BossFile.of(BossFiles.copyId("b11"), "The Crier",
			"A tall figure in a cream robe with a red border. It reads tomorrow's games to the empty seats, and for once it reads today's.",
			line("Read the Bill", "Red rings on the sand and a second later something rises out of each", "Step out of the ring before it lands"),
			line("Cancel", "Two wide red lanes cross through you from corner to corner", "Step off both lanes"),
			line("Dotted Line", "A row of small red rings runs toward whoever it faces", "Stand between two rings and not in one"),
			line("Announce", "A cream wedge is marked in front of it", "Get out of the wedge or behind something"),
			line("Tomorrow", "In the second half gold rings land where you are running to", "Stop or turn and let the ring go where you were heading"),
			line("Last Line", "At half health it steps down onto the sand with net fighters", "It can be reached now. Clear the nets first"));
	}

	private static BossFile launch() {
		return BossFile.of(BossFiles.copyId("a12"), "Minus One",
			"The countdown clock, come down off its post. It always reads one. It is not angry and it wants nobody near the rocket before the count is done.",
			line("The Count", "A blue ring is marked under each of you, one after another", "Step out of your ring before it lands"),
			line("Vapour Roll", "Six pale lanes run out from its middle", "Stand between two lanes or be thrown back"),
			line("Arms Swing", "Three red lanes swing round the floor one after another", "Step off each. After the last it holds for five seconds, so hit it then"),
			line("Frost Drop", "Cold rings land on everyone and round the one it is after", "Step out of your ring"),
			line("Vent", "In the second half two rings of the floor go off", "Stand right against it or well outside"));
	}

	private static BossFile valhalla() {
		return BossFile.of(BossFiles.copyId("g2"), "The Thrice Fallen",
			"Keeper of Copy G-2. The one fighter in the yard who got up so many times he grew. The hall is still singing the same line.",
			line("Axe Lanes", "Three pale blue lanes are drawn from him toward whoever he faces", "Step between the lanes"),
			line("Shield Rank", "Bronze rings are marked under each of you and round him", "Step out of your ring"),
			line("Again", "A ring lands under each of you and the same ring lands again two seconds later", "Leave the ring and do not come back to it"),
			line("Fall", "He kneels for nine seconds and takes a great deal of harm. A wide blue ring is then marked", "Hit him hard, then get well outside the ring"),
			line("Roof of Shields", "In the second half eight of nine bronze circles in three rows are marked", "Get into the one square that is left open"));
	}

	private static BossFile gardens() {
		return BossFile.of(BossFiles.copyId("c11"), "The Flyman",
			"A thin figure in black who works the ropes of the fly loft. He was told to hold the line until the call and nobody has called. He cannot let go.",
			line("Counterweight", "Amber rings are marked under each of you and beside the one he is after", "Step out of your ring before it lands"),
			line("Flat Down", "Three wide cream lanes are drawn across the floor, aimed at three of you", "Step off each lane as it comes"),
			line("Change of Scene", "A green ring is marked under each of you", "Step out of it, or know that it puts you on the far side of the room"),
			line("Hauled Line", "Two pale lanes cross through his middle", "Stand between the lanes"),
			line("Scenery Down", "In the second half four red lanes fall through the middle one after another", "Step off each. After the last he holds for five seconds, so hit him then"),
			line("Gridiron", "In the second half two rings of the floor come down", "Stand right against him or well outside"));
	}

	private static BossFile voyage() {
		return BossFile.of(BossFiles.copyId("b12"), "The Purser",
			"A thin figure in a white jacket with gold buttons and every key on the ship on one ring. It wants every passenger in the right cabin.",
			line("Shutting Doors", "Three rows of pale lines are drawn between it and you, each with a gap", "Walk through the gap in each row"),
			line("Wrong Class", "Two red bands are drawn across the floor and one is left clear", "Stand in the clear band"),
			line("Master Key", "Two gold lanes are drawn side by side, then it counts for four seconds", "Leave both lanes. Hit it hard while it counts"),
			line("Dinner Gong", "Gold circles are drawn in a ring round it and one in the middle", "Stand between two circles"),
			line("Overbooked", "In the second half three pale lanes cut across the floor in turn", "Stand between the lanes"));
	}

	private static BossFile dayBefore() {
		return BossFile.of(BossFiles.copyId("c12"), "The Tile Dog",
			"Keeper of Copy C-12. The mosaic dog from a doorstep. Hit it and the tiles fly. Then it pulls more from the walls.",
			line("Chain Lunge", "A pale lane is drawn from it", "Step out of the lane"),
			line("Pull Tiles", "A gold line is drawn from it to the nearest wall", "Stand in the line to cut it and keep it from the walls"),
			line("Mosaic Sweep", "Three black lanes are drawn across the floor", "Step off each lane as it comes"),
			line("Bark", "A pale ring is drawn round it", "Stand close in or well out"),
			line("Tile Burst", "Red rings are drawn on everyone", "Step out of your ring"));
	}

	private static BossFile library() {
		return BossFile.of(BossFiles.copyId("d11"), "The Shelver",
			"Keeper of Copy D-11. A long figure on a ladder with arms enough to hold a scroll in each. Reading is allowed. It puts back what is out of place.",
			line("Put Back", "amber rings are drawn under each of you and two more round its target.", "Step out of your ring before it lands."),
			line("Rolling Ladder", "two ladders roll the floor on their rails, aimed at two of you. Brown lanes first.", "Step off each lane as it comes."),
			line("Shelves Shift", "three aisles of shelf slide across the floor in turn. Cream lanes first.", "Stand in the gaps between the lanes."),
			line("Quiet Please", "a dark ring is drawn under each of you. Whoever is in it is cut and slowed.", "Step out of your ring."),
			line("Overdue", "in the second half a red ring is drawn under each of you, and a second one after it.", "Step out of both rings."),
			line("The Catalogue", "in the second half rings are drawn inside rings. After the last it stops to write.", "Stand between the rings. Hit it hard while it writes."));
	}

	private static BossFile greatfire() {
		return BossFile.of(BossFiles.copyId("d12"), "The Firebreak",
			"Keeper of Copy D-12. The gap made when houses are pulled down to stop a fire, walking. It wants the fire out.",
			line("Pull Down", "three lanes of house fronts fall, a gap between each. It then stands still.", "Stand in a gap. Hit it hard while it stands."),
			line("Hook Haul", "a thin grey line is drawn to one of you. A hook hauls in whoever is on it.", "Step off the line."),
			line("The Gap", "five orange lanes cut the floor and one is left clear.", "Stand in the clear lane."),
			line("Backfire", "orange rings are drawn under everyone and round the one it is after.", "Step out of your ring."),
			line("Flare Up", "in the second half two rings burn. Close in and far off are safe.", "Stand close in or well out."));
	}

	private static BossFile ranks() {
		return BossFile.of(BossFiles.copyId("e11"), "The Far Bookend",
			"Keeper of Copy E-11. The other one of the pair, four times the size and facing the other way. It never moves. As its health goes the ranks on both sides lean further in.",
			line("No Bow", "Three pale lines cross where one of you stands. Nobody at the far end has a bow", "Step out of the crossing"),
			line("Felt Slide", "Three wide green lanes run across the floor and throw whoever is on them over it", "Stand between the lanes"),
			line("Close Up", "The half of the floor its target is on is pushed together, then the other half", "Go across and back. Then it has let go for five seconds, so hit it hard"),
			line("Loose Paint", "Circles in four colours are drawn under each of you and round its target", "Step out of the circles"),
			line("Dominoes", "Below three quarters the row on its target's side goes over, one after another", "Cross to the other side of the floor"),
			line("Straight Look", "Below half it has looked round. A pale line is drawn down the middle of the floor", "Stand to one side of it"));
	}

	private static BossFile pyramid() {
		return BossFile.of(BossFiles.copyId("f11"), "The Plummet",
			"Keeper of Copy F-11. The bob on its line. It swings over one of you in long arcs and everything leans after it. At the bottom of an arc it is slow and can be hurt.",
			line("Loose Stones", "Pale lanes run down the slope and one goes through each of you. Stones slide along them", "Step out of the lanes"),
			line("Set Square", "Two red lines cross under each of you, one a little after the other", "Stand in a corner between them"),
			line("Straight Down", "It stops over one of you and drops where the red circle is. A ring round it jumps up next", "Leave the circle, then run in. It is stuck, so hit it hard"),
			line("Round It Goes", "Below two thirds it goes round the edge, low and fast", "Stand in the middle"),
			line("Unset", "Below two thirds rough stone comes up in circles under each of you", "Step out of the circles"));
	}

	private static BossFile crossing() {
		return BossFile.of(BossFiles.copyId("e12"), "The Painted Bull",
			"Keeper of Copy E-12. The head of the column. From the side he is paint and nothing touches him. From in front and from behind he is the edge of a board. Hit him there.",
			line("Straight On", "He turns to face one of you and a long red lane shows where he will go", "Hit him, then leave the lane. At the end he is stuck. Hit him from behind"),
			line("Broad Side", "A wide gold ring lies round him. Then he swings round on the spot like a door", "Run in under his belly or out past the ring"),
			line("The Bell", "Three bands of ground jump up one after another, one with each stroke of the bell", "Step over into a band that has just jumped"),
			line("Mind the Feet", "Grey circles lie under each of you and a foot comes down in every one", "Step out of the circles"),
			line("Off the Wall", "Below two thirds snow comes loose. A broad white lane shows where it goes across", "Leave the lane or stand behind him while his side is to the rock"),
			line("Round He Goes", "Below a third he walks round the edge of the place", "Stand in the middle. When he comes towards you he is an edge again"));
	}

	private static BossFile firstFlight() {
		return BossFile.of(BossFiles.copyId("f12"), "The Headwind",
			"The one gust, gathered. There is nothing in it but the sand it carries. It can only be struck from in front by somebody walking into it. From anywhere else a blow goes through.",
			line("Gale", "It breathes in and a wide pale fan opens in front of it", "Get behind one of the screens. Without one you are blown down the whole beach"),
			line("Sandblast", "Lanes open the way it blows, one through each of you and more beside them", "Step to the side. They run straight past you to the fence"),
			line("Lull", "It drops and the wind stops for four seconds. Then a grey ring closes round it", "Run in and strike from any side. Leave when the ring shows"),
			line("Updraught", "Pale rings light up under each of you and in between", "Step out, or go up and drift. Crouch to come down again"),
			line("Backs Round", "Under two thirds of its health a grey lane as wide as a room runs from it", "Leave the lane. It blows from over there now, so stand on the other side of a screen"),
			line("Spindrift", "Under two thirds of its health rings light up from the middle out, one by one", "Stand between two of them and stay there"));
	}
}
