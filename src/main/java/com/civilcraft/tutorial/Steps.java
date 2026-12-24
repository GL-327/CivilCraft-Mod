package com.civilcraft.tutorial;

import com.civilcraft.tutorial.Step.Effect;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import org.jspecify.annotations.Nullable;

/**
 * The tutorial, in order. Everything a step points at is a name looked up while the game runs. The marks in braces are filled in by
 * {@link Words} for the client that reads them and by {@link Lines} for the player.
 */
final class Steps {
	/** Station type ids the steps point at. */
	static final String SHOP = "shop_tools";
	static final String SHOP_FALLBACK = "shop_food";
	static final String LECTERN = "enchanting_lectern";
	static final String ANVIL = "capitol_reforge_anvil";
	static final String ANVIL_FALLBACK = "reforge_anvil";
	static final String ALTAR = "slayer_altar";
	static final String AUCTIONEER = "auction_master";
	/** Marks of the Capitol's pieces, named {@code piece.mark}. */
	static final String START = "arrivals_court.map_plinth";
	static final String BOARD = "practice_yard.bounty_board";
	static final String FIGHT = "practice_yard.fight_centre";
	static final String AUCTION_ROOM = "auction_room.bidders_floor";
	static final String DESK = "doorway_hall.desk";
	static final String DOORWAY = "doorway_hall.ring_mount";
	/** The ends of the ring across its middle, for its size and the way it faces. */
	static final String RING_EAST = "doorway_hall.ring_slot_a";
	static final String RING_WEST = "doorway_hall.ring_slot_e";
	/** The copy the doorway leads to. */
	static final String COPY = "1.5";
	/** The step that walks through the real doorway. */
	static final String THROUGH = "door_through";
	/** The disc steps in the copy, one for each of the six numbered steps The Leaflet prints. */
	static final int DISCS = 6;

	/** How close to the middle of a disc counts as on it. The disc is 5.6 blocks wide and the copy reads its step out within 6. */
	static final double DISC_REACH = 5;
	static final int PRACTICE_COINS = 500;
	static final String LAST = "finish";

	/** How the signal of a step starts that wants a menu entry opened. The entry's name follows in lower case. */
	static final String ENTRY = "entry:";
	private static final String AUCTION = "auction_use";
	private static final String NEXT = " {Next} to go on.";

	static final List<Step> ALL = List.of(
		Step.of("wake", "Welcome, {name}. This walk shows you round one thing at a time. {Next} when you have read a line. "
			+ "You can skip a step, stop or come back to it with /tutorial.", "{Next} to go on").build(),
		Step.of("walk", "First we walk. Follow the sparks on the ground to the map table under the middle of the dome. The line over your hotbar says how far it is.",
			"Walk to the map table").at(Anchor.marker(START), capitol()).until(Done.near(3)).optional().build(),
		Step.of("map", "This is the whole city, small. {Click} the table and you get a list of everything here. Pick a place and an arrow leads you to it. "
			+ "/where does the same from anywhere in the city.", "{Click} the map table").at(Anchor.marker(START), capitol()).until(Done.signal("where")).optional().build(),
		Step.of("hub", "This is how you open the menu: {menu}. Typing /cc does the same.", "Open the menu")
			.until(Done.signal("hub")).build(),
		Step.of("stats", "Everything starts in this menu. {Click} Your stats, the sheet of paper in the top row. It glows while you look for it.",
			"Menu, then Your stats").until(Done.signal(ENTRY + "your stats")).build(),
		Step.of("stats_read", "That is you. Health, defense and mana stand over your hotbar too. Better gear and higher levels raise them. {Close}, then {next}.",
			"{Next} to go on").build(),
		Step.of("skills", "Open the menu again and {click} Skills, the bottle in the top row.", "Menu, then Skills")
			.until(Done.signal(ENTRY + "skills")).build(),
		Step.of("skills_read", "You get better at what you do. Dig and your mining rises. Fight and your combat rises. At some levels you choose a perk. "
			+ "{Close}, then {next}.", "{Next} to go on").build(),
		Step.of("orders", "Next your jobs. Open the menu and {click} Work Orders, the map in the second row. Three small ones a day pay coins and skill experience.",
			"Menu, then Work Orders").until(Done.signal(ENTRY + "work orders")).build(),
		Step.of("research", "An order pays as soon as it is done. Now open the menu and {click} Research Tree, the beacon in the second row.",
			"Menu, then Research Tree").until(Done.signal(ENTRY + "research tree")).build(),
		Step.of("research_read", "Research opens new recipes and bonuses for good. It takes what you gather. Craft with /craft and look a recipe up with /cr. "
			+ "{Close}, then {next}.", "{Next} to go on").build(),
		Step.of("store", "Now the store. Follow the sparks and {use} the clerk.", "Use the store clerk")
			.at(Anchor.station(SHOP), Anchor.station(SHOP_FALLBACK)).until(Done.signal("station:shop_")).optional().build(),
		Step.of("store_read", "A store sells for coins and buys what you bring. /sell sells what you carry from anywhere. Prices are steep, so earn first. "
			+ "{Close}, then {next}.", "{Next} to go on").build(),
		Step.of("lectern", "Next the Enchanting Lectern. Walk up to it.", "Walk to the lectern")
			.at(Anchor.station(LECTERN), capitol()).until(Done.near(4)).optional().build(),
		Step.of("enchant", "Watch the display. Each enchantment changes what a thing does. Come back with your own things when you can pay for it." + NEXT, "{Next} to go on")
			.at(Anchor.station(LECTERN), capitol()).onEnter(Effect.ENCHANT_DEMO).build(),
		Step.of("gear_walk", "Now the Reforge Anvil. Walk up to it.", "Walk to the anvil")
			.at(Anchor.station(ANVIL), Anchor.station(ANVIL_FALLBACK)).until(Done.near(4)).optional().build(),
		Step.of("gear", "Armour, tools and weapons all do more than they look. Each one says what when you look at it in your pack. This anvil gives them a new bonus." + NEXT,
			"{Next} to go on").at(Anchor.station(ANVIL), Anchor.station(ANVIL_FALLBACK)).onEnter(Effect.GEAR_DEMO).build(),
		Step.of("licence", "Do you like to dig? The Mining Licence grows with every block you mine. In time ores come out smelted, torches go down by themselves "
			+ "and a whole vein breaks at once. It is the iron pickaxe in the menu." + NEXT, "{Next} to go on").build(),
		Step.of("bounty_walk", "Now a bounty. Walk to the board in the practice yard.", "Walk to the board")
			.at(Anchor.marker(BOARD), Anchor.station(ALTAR)).until(Done.near(4)).optional().build(),
		Step.of("bounty_use", "{Use} the board and take the easy one.", "Use the board")
			.at(Anchor.marker(BOARD), Anchor.station(ALTAR)).until(Done.signal("bounty")).optional().build(),
		Step.of("bounty_fight", "There it is and only you can see it. Hit it until it stops.", "Hit the form")
			.at(Anchor.marker(FIGHT), capitol()).until(Done.signal("boss")).onEnter(Effect.BOSS).build(),
		Step.of("auction_walk", "Well done. The real bounties are in the menu and they hit back, so bring good gear. Now walk into the auction room.", "Walk to the auction room")
			.at(Anchor.marker(AUCTION_ROOM), Anchor.station(AUCTIONEER)).until(Done.near(4)).optional().build(),
		Step.of(AUCTION, "{Use} the Auction Master or open Auction House in the menu. There are 500 practice coins in your pocket and they only work here. Buy something.",
			"Buy something").at(Anchor.station(AUCTIONEER), capitol()).until(Done.signal("bought")).onEnter(Effect.COINS).build(),
		Step.of("auction_done", "That {prize} is yours to keep. The practice coins stay behind. You can sell your own things here too, with /ah." + NEXT, "{Next} to go on").build(),
		Step.of("train", "The doorway hall is next. Follow the sparks and read on while you walk. The monorail stops there too: go up the nearest stop tower and "
			+ "{click} the train while it stands. {Click} or sneak to get off again. Riding is free." + NEXT, "{Next} to go on")
			.at(Anchor.marker(DESK), Anchor.marker(DOORWAY)).build(),
		Step.of("bank", "If you die out there you choose when you wake: leave your things "
			+ "where you fell or pay part of your coins to keep them. Coins in the /bank are safer than coins in your purse." + NEXT, "{Next} to go on")
			.at(Anchor.marker(DESK), Anchor.marker(DOORWAY)).build(),
		Step.of("people", "Travel to a friend with /tpa and their name. Stand close and swap things with /trade or send coins with /pay. /spawn always brings you back here." + NEXT,
			"{Next} to go on").at(Anchor.marker(DESK), Anchor.marker(DOORWAY)).build(),
		Step.of("factions", "Play together in a faction. /f starts one for free or asks to join one. A faction shares its progress and can found a town of its own." + NEXT,
			"{Next} to go on").at(Anchor.marker(DESK), Anchor.marker(DOORWAY)).build(),
		Step.of("government", "The people here vote for who runs the site. /vote opens the ballot. /gov shows who holds office and what they changed." + NEXT,
			"{Next} to go on").at(Anchor.marker(DESK), Anchor.marker(DOORWAY)).build(),
		Step.of("pets", "Pets level up along with you and lend you their strengths. See yours with /pets. Fishing has its own gear in /tackle and its own records in /fishlog." + NEXT,
			"{Next} to go on").at(Anchor.marker(DESK), Anchor.marker(DOORWAY)).build(),
		Step.of("finders", "Two things find the way for you. A File Tracer flies towards the player you name. A Lab Finder flies towards the nearest old lab. "
			+ "Labs have doorways in them." + NEXT, "{Next} to go on").at(Anchor.marker(DESK), Anchor.marker(DOORWAY)).build(),
		Step.of("door_desk", "This is the doorway hall. A doorway leads into a copy, a world that grew out of one small thing. This desk chooses which copy. Walk up to it.",
			"Walk to the desk").at(Anchor.marker(DESK), Anchor.marker(DOORWAY)).until(Done.near(3)).optional().build(),
		Step.of("door_walk", "Now the doorway. It is broken and has to be mended by hand. Walk up to it.", "Walk to the doorway")
			.at(Anchor.marker(DOORWAY), capitol()).until(Done.near(3)).onEnter(Effect.DOOR).optional().build(),
		Step.of("door_mend", "Beside it stands a practice ring that only you can see. There are eight ring segments and four aperture leaves in your pack, made for practice. "
			+ "Hold a segment and {use} the ring for each loose piece. Then do the same with the leaves.", "Fit the practice ring")
			.at(Anchor.marker(DOORWAY), capitol()).until(Done.signal("mend")).build(),
		Step.of(THROUGH, "That is how it is done. The real ring is mended too and it stays that way for everyone. "
			+ "When the lights settle, walk through the middle of it. It is safe on the other side.", "Walk through the ring")
			.at(Anchor.marker(DOORWAY), capitol()).until(Done.signal("copy")).build(),
		Step.of("copy_look", "This is copy 1.5, The Leaflet. It is small and bright and nothing here can hurt you. "
			+ "Printed arrows lead round six numbered discs. {Next} and we walk round them.", "{Next} to go on")
			.inCopy().build(),
		disc(1, "Disc 1 is to the north. Step 1 says mine an ore. The pick is free in the chest beside it. Walk to the disc."),
		disc(2, "Disc 2. Step 2 says make a tool. The bench is drawn on the wall for anyone who cannot see it. Walk to the disc."),
		disc(3, "Disc 3. Step 3 says hit the target. It does not mind. Walk to the disc."),
		disc(4, "Disc 4. Step 4 says open a chest. It is the only one and it is not locked. Walk to the disc."),
		disc(5, "Disc 5. Step 5 says read a page. All of it, please. The doorway home is in the middle. Walk to the disc."),
		disc(6, "Disc 6. Step 6 says go home. Walk to the disc to hear the way."),
		Step.of("copy_home", "That is how a copy works. The deeper ones are dangerous and hold ores and gear you find nowhere else. The way home is the doorway in the middle, "
			+ "where you came in. It leads home by itself, so just walk through it. Or {next} here and you are taken home.", "{Next} to go home")
			.inCopy().onLeave(Effect.HOME).build(),
		Step.of(LAST, "That is the walk, {name}. All of it is written down in the guide: type /guide or open Tutorial in the menu. {issue} Have fun.", "All done")
			.until(Done.after(100)).build());

	/** A part of the walk somebody can go back to on its own: the step it starts at and what it is called. */
	record Chapter(String step, String name, String about) {
	}

	static final List<Chapter> CHAPTERS = List.of(
		new Chapter("walk", "From the start", "The whole walk, from the map table on."),
		new Chapter("hub", "The menu", "Your stats, your skills, work orders and research."),
		new Chapter("store", "Stores and gear", "A store, the lectern and the anvil."),
		new Chapter("bounty_walk", "A bounty", "The board and an easy fight."),
		new Chapter("auction_walk", "The auction house", "Buying something with practice coins."),
		new Chapter("bank", "Living here", "Money, friends, factions, votes and pets."),
		new Chapter("door_desk", "The doorway", "Mending a ring and a walk round a copy."));

	private Steps() {
	}

	/**
	 * What a step says to this player. Most say the same to everybody. A few depend on what has happened: whether the prize was bought
	 * and handed over, and whether somebody mended the hall's doorway on an earlier day.
	 */
	static String says(Step step, TutorialData data, boolean doorRuns) {
		return switch (step.id()) {
			case "auction_done" -> !data.bought ? "The auction house is there whenever you want it, with /ah. The practice coins stay behind." + NEXT
				: data.prizeTaken ? step.says() : "That was practice. Everybody gets one prize and you have yours. The practice coins stay behind." + NEXT;
			case "door_walk" -> doorRuns ? "Now the doorway. Somebody mended this one before you. The ones you find out there are broken. Walk up to it." : step.says();
			default -> step.says();
		};
	}

	/** The menu entry a step wants opened, in lower case, or null when it wants none. */
	static @Nullable String entry(Step step) {
		if (step.done().kind() == Done.Kind.SIGNAL && step.done().signal().startsWith(ENTRY)) {
			return step.done().signal().substring(ENTRY.length());
		}
		return switch (step.id()) {
			case AUCTION -> "auction house";
			case "bounty_use" -> "bounties";
			default -> null;
		};
	}

	/** Whether the tutorial's auction house comes at or after this step, so that going back to it means buying again. */
	static boolean beforeTheAuction(Step step) {
		return indexOf(step.id()) <= indexOf(AUCTION);
	}

	/** The step that walks to disc {@code k}, named for it. Its place is the middle of that disc in the copy. */
	private static Step disc(int k, String says) {
		return Step.of("copy_disc_" + k, says, "Walk to disc " + k).at(Anchor.copy(COPY + ":" + k), capitol()).until(Done.near(DISC_REACH)).inCopy().optional().build();
	}

	private static Anchor capitol() {
		return Anchor.NONE;
	}

	static Step first() {
		return ALL.getFirst();
	}

	static @Nullable Step byId(@Nullable String id) {
		for (Step step : ALL) {
			if (step.id().equals(id)) {
				return step;
			}
		}
		return null;
	}

	static int indexOf(String id) {
		for (int i = 0; i < ALL.size(); i++) {
			if (ALL.get(i).id().equals(id)) {
				return i;
			}
		}
		return -1;
	}

	/** The step after this one, passing over the steps inside the copy when it cannot be entered. Null after the last. */
	static @Nullable Step after(Step step, boolean copyOpen) {
		for (int i = indexOf(step.id()) + 1; i < ALL.size(); i++) {
			Step next = ALL.get(i);
			if (copyOpen || next.place() != Step.Place.COPY) {
				return next;
			}
		}
		return null;
	}

	/** The step before this one on the same side of the doorway, or null when there is none to go back to. */
	static @Nullable Step before(Step step, boolean inCopy) {
		for (int i = indexOf(step.id()) - 1; i >= 0; i--) {
			if (ALL.get(i).place() == Step.Place.COPY == inCopy) {
				return ALL.get(i);
			}
		}
		return null;
	}

	/** Every station type, marker and copy the steps look for, so a builder knows what to supply. */
	static Set<String> anchorNames() {
		Set<String> names = new LinkedHashSet<>();
		for (Step step : ALL) {
			for (Anchor anchor : List.of(step.anchor(), step.fallback())) {
				if (!anchor.none()) {
					names.add(anchor.kind().name().toLowerCase() + ":" + anchor.name());
				}
			}
		}
		return names;
	}
}
