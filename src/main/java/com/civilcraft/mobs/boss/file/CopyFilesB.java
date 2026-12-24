package com.civilcraft.mobs.boss.file;

import static com.civilcraft.mobs.boss.file.BossFile.line;

import java.util.List;

/** Boss files for the keepers of the last copies, from the Faller to the Bottom. Between has no keeper and so no file. */
final class CopyFilesB {
	private CopyFilesB() {
	}

	static List<BossFile> all() {
		return List.of(faller(), coldFire(), fairground(), stoppedStorm(), surface(), nursery(), rustSea(), negative(), orrery(),
			lastReading(), staticCopy(), seam(), doors(), almostNothing(), bottom());
	}

	private static BossFile faller() {
		return BossFile.of(BossFiles.copyId("46"), "The Faller",
			"A rope worker who fell in 1998. The copy kept him mid-fall and gave him a floor late.",
			line("Dropped Kit", "Four rings mark the floor round you", "Leave the rings before they land"),
			line("Tumble", "Two long lanes cross on you, the second a moment after the first", "Clear the first lane then the second"),
			line("Slack", "A rope line runs from him to each of you", "Step off the line before it goes tight"),
			line("The Floor Goes", "A ring covers the whole floor and an anvil sound lands", "Be in the air when it ends. Jump"),
			line("Goes Past", "Under 60 percent a voice says somebody goes past and wide lanes show", "Leave each lane before its turn comes"),
			line("Ropehands and Spotters", "He says sorry at 60 percent and sends helpers. More come at 30", "Kill the helpers before they stack up"));
	}

	private static BossFile coldFire() {
		return BossFile.of(BossFiles.copyId("52"), "The Cold Stove",
			"Stove nine of a camp that was told to keep everyone warm. The copy took the order and kept it.",
			line("Open Door", "The iron door groans and a blue cone shows on the floor", "Leave the cone. A hit chills you"),
			line("Swap", "A voice says blue takes the burned and amber takes the cold", "Burned, stand in blue. Chilled, stand in amber"),
			line("Pilot Lights", "Blue circles mark each person and the one it faces", "Walk out of your circle before it lights"),
			line("Flue Run", "An amber lane runs from the stove to each of you", "Step sideways out of the lane"),
			line("Burn Out", "Under 60 percent an amber ring burns the outer floor then a blue one closes", "Stand right beside the stove inside both rings"),
			line("Stokers and Coatless", "The stove puts another log on at 60 percent and shuts the damper at 30", "Kill the helpers that come out"));
	}

	private static BossFile fairground() {
		return BossFile.of(BossFiles.copyId("57"), "The Ringmaster's Coat",
			"A tailcoat left in a tent after the last act. The copy kept the show going with nobody in it.",
			line("Chase Lights", "Bulb circles flash round the ring one by one with rising notes", "Leave each bulb before the next one lights"),
			line("Spotlight", "One person is lit and a ring of dark covers the rest of the tent", "Step inside the lit circle"),
			line("Confetti Cannon", "Four red rings mark the floor round you", "Leave the rings before they land"),
			line("Cane Flourish", "Three lanes fan from the coat toward each of you", "Get well to the side of all three"),
			line("Carousel Arm", "Act two. Two arms turn round the ring a step at a time", "Run with the arms or stand where they have been"),
			line("Curtain Call", "Act three. Red strips close in from both sides toward the middle", "Stand in a strip that has just struck"));
	}

	private static BossFile stoppedStorm() {
		return BossFile.of(BossFiles.copyId("63"), "The Last Bolt",
			"The lightning of a storm that stopped mid-strike. The copy kept the flash and never let it land.",
			line("Hanging Hail", "Ice rings hang over the floor and over each of you", "Leave your ring before they all drop together"),
			line("Where You Were", "A ring forms under each of you again and again", "Keep running so each ring lands behind you"),
			line("Fork", "A lane runs to each of you and two branches split halfway along", "Clear the main lane and both branches"),
			line("Let Go", "A wide ring marks the floor and a flat beacon note plays", "Stay close to it or outside the ring. If held, leave the circle at your feet"),
			line("Afterglow", "Four rings march in a row from it toward you", "Step off the row"),
			line("The Last Strike", "Under 60 percent wide columns mark each of you and the middle", "Leave your circle at once. It is large"));
	}

	private static BossFile surface() {
		return BossFile.of(BossFiles.copyId("68"), "What Waves Back",
			"Something in a pool that raised a hand until somebody raised one back. The copy kept the water and the twin.",
			line("Replay", "It goes still for two seconds and watches where you walk", "Leave each footprint ring. Do not walk the same path"),
			line("Two Sides", "Rings mark each of you and the matching spot across the pool", "Leave both. On the middle line there is only one"),
			line("Ripples", "Six silver rings spread round it", "Stay out of the rings and step clear before they land"),
			line("Light Across", "Pale lanes run through it toward each of you", "Step sideways out of the lane"),
			line("From Below", "Under 60 percent dark rings form under each of you", "Move off the ring before it rises"),
			line("Wave", "Under 60 percent a voice says it lifts a hand and a big ring shows", "Keep moving a few blocks. Standing still waves back"));
	}

	private static BossFile nursery() {
		return BossFile.of(BossFiles.copyId("74"), "The Favourite",
			"A toy loved until it had been mended past counting. The copy holds every mend at once and means no harm.",
			line("Hold Tight", "A wide ring marks the spot where you stand", "Leave the ring. Caught, you are slowed for three seconds"),
			line("Bedtime", "The lamp goes out and three hand rings show round each of you", "Leave the one under you and the two you might run to"),
			line("Tidy Up", "Three broad lanes sweep the floor along the way you are facing", "Stand in the gaps between the lanes"),
			line("Seams Give", "Five rings circle it and one marks you", "Leave your ring and keep clear of the rest"),
			line("Back in the Box", "Under 60 percent the whole floor is marked and three small boxes glow", "Stand inside an open box before the lid comes down"),
			line("Mended Friends", "It is sewn up again at 60 percent and holds out both arms at 30", "Kill the helpers as they arrive"));
	}

	private static BossFile rustSea() {
		return BossFile.of(BossFiles.copyId("79"), "The Thirteenth Walker",
			"The thirteenth walking frame of a fleet that rusted where it stood. The copy kept the pilot inside.",
			line("Footfalls", "A ring marks where you stand and again where you went, five times", "Keep moving. Standing still is the mistake"),
			line("Lamp Sweep", "A lamp beam turns round like a clock hand, lane after lane", "Run with the lamp as it turns"),
			line("Flake Fall", "Rust rings fall round it and under each of you", "Leave your ring before it lands"),
			line("Cable Whip", "A cable lane runs from it to each of you", "Step out of the lane"),
			line("Seize", "Under 60 percent one person is dragged across the floor toward its cockpit", "Run away from it and keep out of the ring round it"),
			line("Pilot and Spotter", "A hatch opens at 60 percent and the lamp goes red at 30", "Kill the helpers that climb out"));
	}

	private static BossFile negative() {
		return BossFile.of(BossFiles.copyId("85"), "The Undeveloped",
			"A glass plate in a view camera, exposed once to nothing. The copy develops it again on demand.",
			line("Develop", "A line says the plate shows a mouth, a wall, a crowd or a hand", "Leave the cone, the bands, the ring or the fan it marks"),
			line("Flash", "A voice says look away and a huge ring covers the floor", "Turn your back on the plate. Facing it hurts and blinds"),
			line("Second Exposure", "A ring forms where you stand and another where you go next", "Leave the first ring then clear the second"),
			line("Contact Sheet", "Nine frames of floor light up, some now and the rest a moment later", "Move to an unlit frame then move again"),
			line("Dust", "A dark ring forms under each person", "Leave your ring before it lands"),
			line("Afterimages and Strobes", "The plate shows a face at 60 percent and loses the light at 30", "Kill the helpers as they come"));
	}

	private static BossFile orrery() {
		return BossFile.of(BossFiles.copyId("91"), "The Moon Left Over",
			"A model of the heavens built by a station that counted worlds. It was copied with one body more than the count.",
			line("Terminator", "A pale band and a dark band mark the floor with a thin seam between", "Stand on the seam between the bands"),
			line("Hour Hand", "Nine lines open one after another across half the circle", "Stay on the free half or run with the sweep"),
			line("Perigee", "A wide ring marks whoever stands furthest out", "Leave the ring. Stay closer in so it picks somebody else"),
			line("Craters", "Grey rings mark each of you and a spot beside you", "Leave both rings"),
			line("New Moon", "Under 60 percent darkness falls and a ring marks where each of you stood", "Move away from where you stood when the dark came"),
			line("Nudgers and Counters", "A second shadow rises at 60 percent. The light leaves it at 30", "Kill the helpers as they arrive"));
	}

	private static BossFile lastReading() {
		return BossFile.of(BossFiles.copyId("100"), "The Closing Crew",
			"The night crew of a closing post, copied as they locked up. Nobody told them the shift was over.",
			line("Headcount", "A ring forms under each person and the counter says to stand apart", "Spread out. Each other person in a ring adds to the hit"),
			line("Lock Up", "Six of eight door lanes mark the floor in turn", "Stand in the pair of open doors side by side"),
			line("Pressure Ring", "Six steam jets ring each person round a quiet middle", "The middle is safe but it raises your reading"),
			line("Weld", "The sealer says hold still and a hot lane runs to each of you", "Leave the lane. It keeps burning for four seconds"),
			line("Final Count", "Under 60 percent a siren climbs and a huge ring covers the floor", "Keep moving. Standing still makes your count high"),
			line("Watchman and Counter", "The foreman sends help at 60 percent and puts the lights out at 30", "Kill the helpers as they come"));
	}

	private static BossFile staticCopy() {
		return BossFile.of(BossFiles.copyId("103"), "The Carrier Wave",
			"A signal left running after everything it carried had stopped. The copy kept the carrier and nothing else.",
			line("Between Beats", "Its body goes out on a low note and nothing touches it", "Hold your attacks until it shows again"),
			line("Scan Line", "Seven rows of the floor light up one after another", "Stand in a row after it has struck"),
			line("Ghosting", "A bell sounds and it goes quiet, then rings form where you were", "Keep moving after the bell"),
			line("Noise Burst", "Small grey rings pop up across the floor one by one", "Weave between them and leave your own"),
			line("Channel Change", "Under 60 percent four quarters light up and one is white", "Stand in the white quarter"),
			line("Dead Air", "Under 30 percent three white circles show and a voice says get into the picture", "Stand inside a white circle"));
	}

	private static BossFile seam() {
		return BossFile.of(BossFiles.copyId("104"), "Both Of It",
			"Two bodies cut from one seam, one on the floor and one on the ceiling. The copy joined them and they disagree.",
			line("Floor Stamp", "Warm rings mark every person", "Leave your ring before it lands"),
			line("Ceiling Drop", "Cold rings mark each of you and a few empty places", "Leave your ring before the rock lands"),
			line("They Disagree", "Two lanes cross on you, one warm and one cold", "Leave both lanes"),
			line("Up Or Down", "Two words are said and the second one counts", "After Up be off the ground. After Down be on it"),
			line("The Gap", "Ring and core strike then the band. Under 60 percent it reverses", "Stand clear of the first strike then step onto ground it has hit"),
			line("Squeezed and Underhang", "The roof half stops agreeing at 60 percent. There is no room at 30", "Kill the helpers as they come"));
	}

	private static BossFile doors() {
		return BossFile.of(BossFiles.copyId("112"), "The Doorman",
			"A man hired to keep a door and never told which. The copy kept the job and added doors.",
			line("Hatches", "A ring opens under each person and a second where you stood", "Keep moving off each ring"),
			line("Door in the Air", "A door frame glows high over your head with a ring below it", "Leave the ring or be flung upward"),
			line("Comes Out", "A door frame is drawn behind you and a ring forms there", "Move away from the frame behind you"),
			line("Slam Shut", "Six wide lanes close in from both sides in three steps", "Stand on the line between the walls"),
			line("Turn the Key", "Six lanes sweep round the hall one after another", "Move into a lane after it has struck"),
			line("Open House", "Under 60 percent eight lanes strike then eight more between them", "Stand between lanes then step into one already struck"));
	}

	private static BossFile almostNothing() {
		return BossFile.of(BossFiles.copyId("118"), "What Is Left",
			"What came off the dark floors and was swept up: a chair, a cup, a door, a branch and a glove, held round one lamp.",
			line("Fray", "Rings of pieces fan out in three tiers, outermost first, each with a gap", "Stand in the gap of each ring as it goes"),
			line("Lamplight", "One small lit circle shows on the floor the whole time", "Stand inside the lit circle"),
			line("Thrown Pieces", "A lane runs from it to each of you", "Step out of the lane"),
			line("Come Apart", "Under 60 percent six rings land round the floor then a big one at its start", "Leave the six rings then clear its starting place"),
			line("Lost Pieces", "A piece comes off at 70, 45 and 20 percent and it shrinks", "Kill the dimmers and glimmers sent to fetch it"));
	}

	private static BossFile bottom() {
		return BossFile.of(BossFiles.copyId("124"), "The Machine",
			"The first machine, left at the size of a building where it always stood. The copy still runs its start-up.",
			line("Coolant", "Step one is named and pipes burst from its base along lanes", "Stand between the lanes"),
			line("Spin-Up", "Step three is named and arms turn round it lane after lane", "Run the way the arms go"),
			line("Ignition and Pressure", "Rings open under everyone and pistons come down", "Leave your ring then clear the big ring round the base"),
			line("Load", "A cable lane runs to each of you and winds you in", "Leave the lane. Keep clear of the ring round the base"),
			line("Open The Door", "Under 60 percent a wide lane runs to the far wall three times", "Leave the lane. For the wave stand in a band it has passed"),
			line("Stand Down", "Under 25 percent a slow ring covers the room except one green circle", "Stand inside the green circle"));
	}
}
