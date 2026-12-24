package com.civilcraft.mobs.boss.file;

import static com.civilcraft.mobs.boss.file.BossFile.line;

import java.util.List;

/** Boss files for the keepers of the A copies. The Leaflet has no keeper and so no file. */
final class CopyFilesC {
	private CopyFilesC() {
	}

	static List<BossFile> all() {
		return List.of(morning(), welcomeTo(), lowTide(), margin(), pane(), windowsill(), oneBrick(), outlookFine(), patchwork(), pleaseHold());
	}

	private static BossFile morning() {
		return BossFile.of(BossFiles.copyId("a1"), "Ten Past",
			"The alarm clock off the landing table. It went off at ten past eight and nobody came up to stop it.",
			line("Alarm", "Three rings pulse out from it over the same ground", "Stand inside the rings or well outside them"),
			line("Toast Pops", "Circles show under each of you and one more beside", "Step out of your circle"),
			line("Door Slam and Steam", "Four lanes cross at it or six circles ring it", "Stand between the lanes or between the circles"),
			line("Snooze Button", "A wide circle grows under it with a low note", "Get well away from it"),
			line("Quarter Past", "Under half health its hands sweep the floor as two long lines", "Leave each line before it strikes"));
	}

	private static BossFile welcomeTo() {
		return BossFile.of(BossFiles.copyId("a2"), "The Gantry",
			"The sign over the road that every other sign was copied from. It still says two miles.",
			line("Roundabout", "Eight spokes light one after another as they turn", "Run round with the spokes"),
			line("Request Stop", "A grid of circles covers the floor but one cell", "Stand in the cell left open"),
			line("Fingerposts", "A lane points from it to each of you", "Step out of the lane"),
			line("Roadworks", "Cones of circles land round whoever it marks", "Leave the ring of circles"),
			line("Diversion", "Under 60 percent two wide lanes cross one after the other", "Clear the first then the second"),
			line("Wrong Turn", "A circle at your feet. It turns you round if it lands", "Walk out of it and look again"));
	}

	private static BossFile lowTide() {
		return BossFile.of(BossFiles.copyId("a3"), "Slack Water",
			"The moment between the tide going out and coming in. It is the only part of the tide that is left.",
			line("Ebb", "Everyone is drawn out toward a ring at the rim", "Walk back in to the middle"),
			line("Set of Waves", "Seven rows of circles march across the dock", "Stand where the last row has passed"),
			line("Slack", "It goes still and marks where each of you stands", "Move off your mark"),
			line("Backwash and Rip Current", "Circles in a row toward one of you or lanes at all of you", "Step to the side"),
			line("The Flood", "Under 60 percent all but one small island is marked", "Run to the island"));
	}

	private static BossFile margin() {
		return BossFile.of(BossFiles.copyId("a4"), "The Red Pen",
			"It went through the page marking what it did not like. Nobody told it the report was finished.",
			line("Strike Through", "Two strokes cross the floor at right angles", "Stand in a corner between them"),
			line("Cross Out", "A grid is struck in an X and then a plus", "Move from the X cells to the plus cells in time"),
			line("See Me", "A long stroke runs at each of you with a dot where you stand", "Step off the stroke and the dot"),
			line("Circle It and Margin Run", "A ring at one of you or three long lines down the page", "Leave the ring. Find the line left out"),
			line("Page Turn", "Under 60 percent three spokes sweep round one after another", "Follow behind each spoke"));
	}

	private static BossFile pane() {
		return BossFile.of(BossFiles.copyId("a5"), "The Last Passer-by",
			"Whoever walked past the window on the day and was caught in the glass. It keeps one step behind.",
			line("Step Behind", "A mark lands where you stood a moment ago", "Keep moving forward"),
			line("Second Edge", "A lane at you and a thinner one beside it a beat later", "Stand in the first lane once it has struck"),
			line("Reflection", "Your spot and its mirror across the room are both marked", "Leave your spot and keep off the mirror one"),
			line("Shards and Passing Through", "Rings of glass round one of you or lanes at everyone", "Step clear to the side"),
			line("Doubling", "Under half health it and its image each throw a ring with a gap in the middle", "Stand in a gap"));
	}

	private static BossFile windowsill() {
		return BossFile.of(BossFiles.copyId("a6"), "The Can",
			"The watering can that comes round once a week. Nothing it does is meant to hurt.",
			line("Tip", "Two rings of water go out one after the other", "Stand on the dry ground between them"),
			line("Weekly", "Each of you is watered in turn a second apart", "Keep moving until your turn has passed"),
			line("Sprinkle and Spout", "Circles round one of you or a lane straight at them", "Step out to the side"),
			line("Overwater", "Under 60 percent the whole saucer is marked but the ground by the can", "Run in close to the can"));
	}

	private static BossFile oneBrick() {
		return BossFile.of(BossFiles.copyId("a7"), "The Gaffer",
			"Told to watch the lay and never told it was finished. The line is still a little out.",
			line("Lay a Course", "Five courses cross the floor one after another with one left out", "Stand in the gap"),
			line("Plumb Drop", "A circle shows under each of you", "Step out of it"),
			line("Slop", "Three lumps land round each of you and slow whoever they catch", "Keep clear of the lumps"),
			line("Set Square", "Four lanes run out from it at right angles", "Stand between two lanes"),
			line("Topping Out", "Under 60 percent cells fall from the middle outward", "Stay ahead of them or go in behind"));
	}

	private static BossFile outlookFine() {
		return BossFile.of(BossFiles.copyId("a8"), "The Presenter",
			"Whoever stood in front of the weather map and read the outlook. He is only reading it out.",
			line("Bright Spells", "Circles of sun land on and round one of you", "Step out of the circles"),
			line("Isobars", "A bright core and a ring further out with a clear band between", "Stand in the clear band"),
			line("Cold Front", "Three columns of circles go off row after row", "Run the way the front moves"),
			line("Jet Stream", "A lane crosses through each of you side to side", "Step forward or back off it"),
			line("Heat Wave", "Under 60 percent the floor goes hot except three blue circles", "Stand in a blue circle"));
	}

	private static BossFile patchwork() {
		return BossFile.of(BossFiles.copyId("a9"), "The Frame",
			"The frame the first quilt was stretched on. One square is left and no thread will take.",
			line("Running Stitch", "Stitches walk out from it toward one of you a beat apart", "Step off the line of stitches"),
			line("Pleat", "Three wide stripes are struck in turn and one is left alone", "Stand on the stripe left alone"),
			line("Pins and Thread Pull", "Circles near each of you or lanes from it to you", "Keep moving and step aside"),
			line("Patch Over", "Under 60 percent one patch is laid and the rest of the floor is marked", "Stand on the patch"));
	}

	private static BossFile pleaseHold() {
		return BossFile.of(BossFiles.copyId("a10"), "The Next Available Agent",
			"A desk telephone as tall as a house, off the hook. Your call is important to it.",
			line("Press One", "Nine cells and a voice reads out a number", "Stand in the cell it names"),
			line("Eight Bars", "Eight lanes fill in one after another like signal bars", "Stand in a lane that has struck"),
			line("Dial Return", "A hand sweeps once round the floor", "Run ahead of it"),
			line("Transferring You and Queue Jump", "Circles on one of you and round it or lanes at everyone", "Step clear to the side"),
			line("High Call Volumes", "At half health it calls ringers to the queue", "Kill the ringers"));
	}
}
