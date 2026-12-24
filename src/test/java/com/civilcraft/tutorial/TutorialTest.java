package com.civilcraft.tutorial;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.kinds.Leaflet;
import com.google.gson.Gson;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.EnumSet;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.Set;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

class TutorialTest {
	private static final Anchor.Pos ORIGIN = new Anchor.Pos(0, 64, 0);

	private static TutorialData started() {
		TutorialData data = new TutorialData();
		Flow.begin(data, new Random(1));
		return data;
	}

	private static int at(String id) {
		int index = Steps.indexOf(id);
		assertTrue(index >= 0, id);
		return index;
	}

	@Test
	void stepsRunInTheOrderTheWalkTells() {
		String[] order = {"wake", "walk", "hub", "stats", "stats_read", "skills", "skills_read", "orders", "research", "research_read", "store", "store_read",
			"lectern", "enchant", "gear_walk", "gear", "licence", "bounty_walk", "bounty_use", "bounty_fight", "auction_walk", "auction_use", "auction_done",
			"bank", "people", "factions", "government", "pets", "finders", "door_desk", "door_walk", "door_mend", "door_through", "copy_look", "copy_disc_1",
			"copy_disc_2", "copy_disc_3", "copy_disc_4", "copy_disc_5", "copy_disc_6", "copy_home", "finish"};
		for (int i = 1; i < order.length; i++) {
			assertTrue(at(order[i - 1]) < at(order[i]), order[i - 1] + " before " + order[i]);
		}
		Set<String> ids = new HashSet<>();
		Steps.ALL.forEach(step -> assertTrue(ids.add(step.id()), step.id()));
		assertEquals(Steps.LAST, Steps.ALL.getLast().id());
	}

	@Test
	void theStepsInsideTheCopyAreTogetherAndAreSkippedWhenItIsShut() {
		int first = at("copy_look");
		int last = at("copy_home");
		for (int i = first; i <= last; i++) {
			assertEquals(Step.Place.COPY, Steps.ALL.get(i).place());
		}
		assertEquals("copy_look", Steps.after(Steps.byId("door_through"), true).id());
		assertEquals(Steps.LAST, Steps.after(Steps.byId("door_through"), false).id());
		assertNull(Steps.after(Steps.byId(Steps.LAST), true));
	}

	@Test
	void everyAnchorNameIsListedAndHasAFallbackOrNeedsNone() {
		Set<String> names = Steps.anchorNames();
		assertTrue(names.containsAll(Set.of("station:auction_master", "station:slayer_altar", "station:enchanting_lectern",
			"marker:arrivals_court.map_plinth", "marker:practice_yard.bounty_board", "marker:practice_yard.fight_centre",
			"marker:auction_room.bidders_floor", "marker:doorway_hall.desk", "marker:doorway_hall.ring_mount")));
		for (Step step : Steps.ALL) {
			if (step.anchor().kind() == Anchor.Kind.STATION && step.done().kind() != Done.Kind.ACK) {
				assertTrue(step.optional() || step.id().equals("auction_use"), step.id() + " waits on a station and must give up");
			}
		}
	}

	@Test
	void aMissingAnchorFallsBackAndFinallyToTheCapitol() {
		Anchor.Places none = new Anchor.Places() {
			public Anchor.Pos station(String type) {
				return null;
			}

			public Anchor.Pos marker(String name) {
				return null;
			}

			public Anchor.Pos copy(String number) {
				return null;
			}

			public Anchor.Pos capitol() {
				return ORIGIN;
			}
		};
		Anchor.Pos shop = new Anchor.Pos(5, 64, 5);
		Anchor.Places withFallback = new Anchor.Places() {
			public Anchor.Pos station(String type) {
				return type.equals("b") ? shop : null;
			}

			public Anchor.Pos marker(String name) {
				return null;
			}

			public Anchor.Pos copy(String number) {
				return null;
			}

			public Anchor.Pos capitol() {
				return ORIGIN;
			}
		};
		Anchor.Resolved lost = Anchor.resolve(Anchor.station("a"), Anchor.station("b"), none);
		assertEquals(ORIGIN, lost.pos());
		assertFalse(lost.found());
		Anchor.Resolved second = Anchor.resolve(Anchor.station("a"), Anchor.station("b"), withFallback);
		assertEquals(shop, second.pos());
		// A stand-in is a place like any other. Counted as missing, a step at one would pass by itself.
		assertTrue(second.found());
		assertTrue(Anchor.resolve(Anchor.station("b"), Anchor.NONE, withFallback).found());
		assertNull(Anchor.resolve(Anchor.NONE, Anchor.NONE, none).pos());
	}

	/** Every marker a step names is one the Capitol's pieces really draw, so the walk never points at a stand-in. */
	@Test
	void everyMarkerTheStepsAndTheDirectoryNameIsDrawnInASpec() throws IOException {
		Set<String> drawn = new HashSet<>();
		Set<String> stations = new HashSet<>();
		try (Stream<Path> files = Files.walk(Path.of("structures"), 1)) {
			for (Path file : files.filter(f -> f.getFileName().toString().startsWith("capitol_")).toList()) {
				var spec = com.google.gson.JsonParser.parseString(Files.readString(file, StandardCharsets.UTF_8)).getAsJsonObject();
				if (spec.has("marks")) {
					String piece = file.getFileName().toString().replace("capitol_", "").replace(".json", "");
					spec.getAsJsonObject("marks").keySet().forEach(mark -> drawn.add(piece + "." + mark));
				}
				// A place may also be written down under its full name, when it moved to another piece.
				var site = spec.getAsJsonObject("site");
				if (site != null && site.has("markers")) {
					drawn.addAll(site.getAsJsonObject("markers").keySet());
				}
				if (site != null && site.has("stations")) {
					stations.addAll(site.getAsJsonObject("stations").keySet());
				}
			}
		}
		for (String name : Steps.anchorNames()) {
			if (name.startsWith("marker:")) {
				assertTrue(drawn.contains(name.substring("marker:".length())), name);
			}
		}
		for (String name : List.of(Steps.RING_EAST, Steps.RING_WEST)) {
			assertTrue(drawn.contains(name), name);
		}
		for (WhereTo.Place place : WhereTo.PLACES) {
			assertTrue((place.at().kind() == Anchor.Kind.STATION ? stations : drawn).contains(place.at().name()), place.id() + " points at " + place.at().name());
		}
	}

	@Test
	void aPlaceIsFoundByItsWordItsNameOrAPartOfIt() {
		assertEquals("bank", WhereTo.find("bank").id());
		assertEquals("enchant", WhereTo.find("Enchanters' Hall").id());
		assertEquals("doorway", WhereTo.find("doorway hall").id());
		assertEquals("shop_fishing", WhereTo.find("fishing").id());
		assertNull(WhereTo.find("zzz"));
		assertEquals(WhereTo.PLACES.size(), WhereTo.PLACES.stream().map(WhereTo.Place::id).distinct().count());
	}

	private static Anchor.Pos p(double x, double z) {
		return new Anchor.Pos(x, 64, z);
	}

	@Test
	void theRingTakesItsSizeAndWayFromItsMarks() {
		// The doorway hall's marks: the mount at the foot of the ring and its two ends across the middle, three blocks either side.
		Doorway.Shape shape = Doorway.Shape.of(new Anchor.Pos(100, 65, 80), new Anchor.Pos(103, 68, 80), new Anchor.Pos(97, 68, 80));
		assertEquals(3, shape.radius(), 0.001);
		assertEquals(3.5, shape.centre(), 0.001);
		assertEquals(0, shape.yawDegrees(), 0.001);
		assertEquals(3 / 1.7, shape.scale(), 0.001);
		assertEquals(Doorway.Shape.SMALL, Doorway.Shape.of(p(0, 0), p(0, 0), p(0, 0)));
	}

	@Test
	void aStepWaitingOnAMissingStationGivesUp() {
		Step shop = Steps.byId("store");
		assertFalse(shop.met(10, false, Set.of(), Step.MISSING_TICKS - 1, false));
		assertTrue(shop.met(10, false, Set.of(), Step.MISSING_TICKS, false));
		assertFalse(shop.met(10, false, Set.of(), Step.MISSING_TICKS, true));
		assertTrue(shop.met(10, false, Set.of("station:shop_food"), 5, true));
	}

	@Test
	void doneConditionsMeanWhatTheySay() {
		assertTrue(Done.near(3).met(2.9, false, Set.of(), 0));
		assertFalse(Done.near(3).met(3.1, false, Set.of(), 0));
		assertTrue(Done.near(3).met(Double.NaN, false, Set.of(), 0));
		assertFalse(Done.ack().met(0, true, Set.of(), Done.READ_TICKS - 1));
		assertFalse(Done.ack().met(0, false, Set.of(), 1000));
		assertTrue(Done.ack().met(0, true, Set.of(), Done.READ_TICKS));
		assertTrue(Done.signal("entry:skills").met(0, false, Set.of("entry:skills"), 0));
		assertFalse(Done.signal("entry:skills").met(0, false, Set.of("entry:your stats"), 0));
		assertTrue(Done.after(100).met(0, false, Set.of(), 100));
	}

	@Test
	void whatThePlayerReadsFollowsTheWritingRulesOnEveryPlatform() {
		for (boolean bedrock : new boolean[] {false, true}) {
			for (Step step : Steps.ALL) {
				for (String text : List.of(step.says(), step.hint())) {
					Reading.check(Words.fill(text, bedrock));
				}
				// The sidebar has room for 28 letters and puts an arrow and a space before the hint.
				String hint = Words.fill(step.hint(), bedrock);
				assertTrue(hint.length() <= 25, hint);
			}
			for (Steps.Chapter chapter : Steps.CHAPTERS) {
				Reading.check(chapter.name());
				Reading.check(chapter.about());
			}
		}
	}

	@Test
	void whatAStepSaysAfterAnotherDayFollowsThemToo() {
		TutorialData again = started();
		for (Step step : Steps.ALL) {
			for (boolean bought : new boolean[] {false, true}) {
				again.bought = bought;
				Reading.check(Words.fill(Steps.says(step, again, true), true));
			}
		}
		Step done = Steps.byId("auction_done");
		again.bought = false;
		assertFalse(Steps.says(done, again, false).contains("{prize}"), "nothing was bought, so nothing is theirs");
		again.bought = true;
		assertFalse(Steps.says(done, again, false).contains("{prize}"), "bought again, but it was handed over on an earlier day");
		again.prizeTaken = true;
		assertTrue(Steps.says(done, again, false).contains("{prize}"));
		Step door = Steps.byId("door_walk");
		assertTrue(Steps.says(door, again, false).contains("broken and has to be mended"));
		assertTrue(Steps.says(door, again, true).contains("mended this one before you"));
	}

	@Test
	void theCommandThatEndsItIsWrittenDownNowhereButItsOwnClass() throws IOException {
		Path main = Path.of("src/main");
		try (Stream<Path> files = Files.walk(main)) {
			List<Path> mentions = files.filter(Files::isRegularFile).filter(path -> {
				try {
					return Files.readString(path, StandardCharsets.UTF_8).toLowerCase().contains("endciviltutorial");
				} catch (IOException e) {
					return false;
				}
			}).toList();
			assertEquals(1, mentions.size(), mentions.toString());
			assertTrue(mentions.getFirst().endsWith(Path.of("tutorial", "Tutorial.java")));
			String source = Files.readString(mentions.getFirst(), StandardCharsets.UTF_8);
			assertTrue(source.contains("PermissionPredicates.custom(context -> true, false)"), "hidden from the command tree sent to clients");
		}
	}

	@Test
	void aNewPlayerBeginsAndAnExistingOneIsLeftAlone() {
		assertEquals(Flow.Start.BEGIN, Flow.onJoin(new TutorialData(), false, true));
		assertEquals(Flow.Start.SKIP, Flow.onJoin(new TutorialData(), true, true));
		assertEquals(Flow.Start.NOTHING, Flow.onJoin(new TutorialData(), false, false));
		TutorialData skipped = new TutorialData();
		Flow.skip(skipped);
		assertEquals(Flow.Start.NOTHING, Flow.onJoin(skipped, false, true));
		assertTrue(Flow.mayStartFromHub(skipped));
		assertFalse(Flow.mayStartFromHub(started()));
		TutorialData ended = started();
		Flow.end(ended);
		assertEquals(Flow.Start.NOTHING, Flow.onJoin(ended, false, true));
	}

	@Test
	void progressIsSavedAndResumesAtTheSameStep() {
		TutorialData data = started();
		for (int i = 0; i < at("skills"); i++) {
			Flow.advance(data, true);
		}
		TutorialData back = new Gson().fromJson(new Gson().toJson(data), TutorialData.class);
		assertEquals("skills", Flow.current(back).id());
		assertEquals("skills", Flow.resume(back, false).id());
		assertTrue(Flow.running(back));
		assertEquals(data.prize, back.prize);
	}

	@Test
	void resumingAroundTheCopyPutsThePlayerWhereTheyAre() {
		TutorialData inside = started();
		inside.step = "copy_disc_2";
		assertEquals("copy_disc_2", Flow.resume(inside, true).id());
		assertEquals(Steps.LAST, Flow.resume(inside, false).id());
		TutorialData early = started();
		early.step = "hub";
		assertEquals("copy_look", Flow.resume(early, true).id());
		TutorialData late = started();
		late.step = Steps.LAST;
		assertEquals("copy_home", Flow.resume(late, true).id());
	}

	@Test
	void walkingEveryStepEndsInDoneAndLeavesNoCoins() {
		TutorialData data = started();
		TutorialPurse.give(data, Steps.PRACTICE_COINS);
		int steps = 1;
		while (Flow.advance(data, true) != null) {
			steps++;
		}
		assertEquals(Steps.ALL.size(), steps);
		assertEquals(TutorialData.DONE, data.state);
		assertEquals(0, data.coins);
		assertFalse(Flow.running(data));
	}

	@Test
	void theCommandEndsItOnlyForSomeoneInIt() {
		TutorialData data = started();
		TutorialPurse.give(data, 500);
		assertTrue(Flow.end(data));
		assertEquals(TutorialData.ENDED, data.state);
		assertEquals(0, data.coins);
		assertFalse(Flow.end(data));
		assertFalse(Flow.end(new TutorialData()));
	}

	@Test
	void practiceCoinsCannotBeSpentOutsideTheTutorialOrBeyondTheBalance() {
		TutorialData data = new TutorialData();
		assertFalse(TutorialPurse.give(data, 500));
		assertEquals(0, TutorialPurse.balance(data));
		data = started();
		assertTrue(TutorialPurse.give(data, 500));
		assertFalse(TutorialPurse.spend(data, 501));
		assertFalse(TutorialPurse.spend(data, 0));
		assertFalse(TutorialPurse.spend(data, -5));
		assertTrue(TutorialPurse.spend(data, 400));
		assertEquals(100, TutorialPurse.balance(data));
		data.coins = 100;
		Flow.end(data);
		assertEquals(0, TutorialPurse.balance(data));
		assertFalse(TutorialPurse.spend(data, 1));
	}

	@Test
	void theCoinsHaveNoWayIntoTheRealPurse() throws IOException {
		for (Path file : sources()) {
			String source = Files.readString(file, StandardCharsets.UTF_8);
			assertFalse(source.contains("economy.Coins") || source.contains("economy.bank") || source.contains("Treasury"), file.toString());
		}
	}

	/** A ring segment is worth 55,000 coins and an aperture leaf 14,000, so the practice makes neither. */
	@Test
	void thePracticeHandsOutNothingThatIsWorthAnything() throws IOException {
		for (Path file : sources()) {
			String source = Files.readString(file, StandardCharsets.UTF_8);
			assertFalse(source.contains("CustomItems.stack(") || source.contains("CustomItems.resolve("), file + " makes a real item");
		}
	}

	/** The Capitol is rebuilt now and then, so every place comes from a named mark or a station. */
	@Test
	void noPlaceIsWrittenDownAsCoordinates() throws IOException {
		java.util.regex.Pattern fixed = java.util.regex.Pattern.compile("new (BlockPos|Vec3)\\(-?\\d{2,}");
		for (Path file : sources()) {
			assertFalse(fixed.matcher(Files.readString(file, StandardCharsets.UTF_8)).find(), file.toString());
		}
	}

	private static List<Path> sources() throws IOException {
		try (Stream<Path> files = Files.list(Path.of("src/main/java/com/civilcraft/tutorial"))) {
			List<Path> all = files.toList();
			assertTrue(all.size() > 10);
			return all;
		}
	}

	@Test
	void thePrizeIsOneOfEachKindAboutDiamondAndAlwaysTheOnlyAffordableLot() {
		Set<PrizeRoll.Kind> seen = EnumSet.noneOf(PrizeRoll.Kind.class);
		Set<String> ids = new HashSet<>();
		Random random = new Random(7);
		for (int i = 0; i < 400; i++) {
			PrizeRoll.Prize prize = PrizeRoll.roll(random);
			assertNotNull(PrizeRoll.byId(prize.id()));
			assertTrue(prize.id().startsWith("minecraft:diamond_"), prize.id());
			seen.add(prize.kind());
			ids.add(prize.id());
			List<PrizeRoll.Lot> lots = PrizeRoll.lots(prize, random);
			List<PrizeRoll.Lot> affordable = lots.stream().filter(lot -> lot.price() <= Steps.PRACTICE_COINS).toList();
			assertEquals(1, affordable.size());
			assertTrue(affordable.getFirst().prize());
			assertEquals(prize.id(), affordable.getFirst().id());
		}
		assertEquals(EnumSet.allOf(PrizeRoll.Kind.class), seen);
		assertEquals(PrizeRoll.POOL.size(), ids.size());
		assertEquals(new Random(3).ints(5).boxed().toList(), new Random(3).ints(5).boxed().toList());
		assertEquals(PrizeRoll.roll(new Random(11)), PrizeRoll.roll(new Random(11)));
		assertTrue(TutorialPurse.PRIZE_PRICE <= Steps.PRACTICE_COINS);
	}

	@Test
	void theBeginningRollsAPrizeAndAReplayGivesNoSecondOne() {
		TutorialData data = started();
		assertNotNull(PrizeRoll.byId(data.prize));
		assertTrue(Flow.prizeIsGiven(data));
		data.prizeGiven = true;
		assertFalse(Flow.prizeIsGiven(data));
		Flow.end(data);
		Flow.begin(data, new Random(2));
		assertFalse(Flow.prizeIsGiven(data));
		assertFalse(data.bought);
		assertEquals(0, data.coins);
	}

	@Test
	void theCopyStepsWalkTheSixDiscsTheLeafletPrintsInOrder() {
		for (int k = 1; k <= Steps.DISCS; k++) {
			Step step = Steps.byId("copy_disc_" + k);
			assertNotNull(step, "disc " + k);
			assertEquals(Step.Place.COPY, step.place());
			assertEquals(Anchor.Kind.COPY, step.anchor().kind());
			assertEquals(Done.Kind.NEAR, step.done().kind());
			assertTrue(step.optional(), "a disc that cannot be found must not hold the player");
			Anchor.Pos disc = Tutorial.discAt(step.anchor().name());
			assertNotNull(disc);
			int[] at = Leaflet.stepAt(k);
			assertEquals(at[0], disc.x(), 0.001);
			assertEquals(at[1], disc.z(), 0.001);
			assertTrue(step.says().contains("Disc " + k), step.says());
			assertTrue(step.says().contains("Step " + k + " says "), step.says());
			// What the step asks is what the copy prints on its disc.
			String printed = Leaflet.step(k);
			String ask = printed.substring(0, printed.indexOf('.')).toLowerCase(Locale.ROOT);
			assertTrue(step.says().toLowerCase(Locale.ROOT).contains(ask), "the tutorial's disc " + k + " does not say '" + ask + "'");
			assertTrue(step.says().contains("Walk to the disc"), step.says());
		}
		assertEquals(Steps.DISCS, Steps.ALL.stream().filter(step -> step.id().startsWith("copy_disc_")).count());
		assertTrue(at("copy_look") < at("copy_disc_1") && at("copy_disc_6") < at("copy_home"));
	}

	@Test
	void theDiscsAreFoundByNameAndOnlyInTheLeaflet() {
		assertNull(Tutorial.discAt("1.5:0"));
		assertNull(Tutorial.discAt("1.5:7"));
		assertNull(Tutorial.discAt("A1:3"));
		assertNull(Tutorial.discAt("1.5:x"));
		assertTrue(Double.isNaN(Tutorial.discAt("1.5:4").y()));
		// A disc has no height of its own, so a player on the ground over it is on it.
		assertTrue(new Anchor.Pos(0, 70, 0).near(Tutorial.discAt("1.5:1"), 50));
		assertFalse(new Anchor.Pos(0, 70, 0).near(new Anchor.Pos(0, 80, 0), 50));
	}

	@Test
	void theWayHomeAlwaysEndsTheCopySteps() {
		Step home = Steps.byId("copy_home");
		assertEquals(Step.Effect.HOME, home.leave());
		assertEquals(Done.Kind.ACK, home.done().kind());
		assertEquals(Steps.ALL.indexOf(home) + 1, Steps.ALL.indexOf(Steps.byId(Steps.LAST)));
		assertTrue(home.says().contains("doorway in the middle"));
		assertTrue(Words.fill(home.says(), false).contains("tap shift"));
		assertTrue(Words.fill(home.says(), true).contains("press the sneak button"));
		assertEquals(Step.Place.COPY, home.place());
	}

	@Test
	void theRealDoorwayIsWalkedThroughAndNotEnteredByTheTutorialUnlessItWillNot() {
		Step through = Steps.byId(Steps.THROUGH);
		assertEquals(Done.Kind.SIGNAL, through.done().kind());
		assertEquals(Step.Effect.NONE, through.leave());
		assertTrue(through.done().met(0, false, Set.of("copy"), 0));
		// No doorway in the Capitol: taken once at the ring.
		assertTrue(Tutorial.takeThrough(false, false, 1.5, 0));
		assertFalse(Tutorial.takeThrough(false, false, 3, 10_000));
		// A running doorway is walked into and never forced.
		assertFalse(Tutorial.takeThrough(true, true, 1, 10_000));
		// One that does not start is waited for and then the player is carried through.
		assertFalse(Tutorial.takeThrough(true, false, 1, Tutorial.THROUGH_WAIT_TICKS - 1));
		assertTrue(Tutorial.takeThrough(true, false, 40, Tutorial.THROUGH_WAIT_TICKS));
	}

	@Test
	void theMendStepGivesPracticePartsAndTakesBackRealOnesLentBefore() {
		assertEquals(8, PracticeParts.SEGMENTS);
		assertEquals(4, PracticeParts.LEAVES);
		assertEquals(3, PracticeParts.toTakeBack(3, 9));
		assertEquals(2, PracticeParts.toTakeBack(5, 2));
		assertEquals(0, PracticeParts.toTakeBack(0, 4));
		Step mend = Steps.byId("door_mend");
		assertEquals(Done.Kind.SIGNAL, mend.done().kind());
		assertTrue(mend.says().contains("eight ring segments"));
		assertTrue(mend.says().contains("four aperture leaves"));
		TutorialData data = new TutorialData();
		assertEquals(0, data.lentSegments + data.lentLeaves);
	}

	@Test
	void thePracticeRingStandsBesideTheRealOneAlongItsWidth() {
		Doorway.Shape hall = Doorway.Shape.of(new Anchor.Pos(100, 65, 80), new Anchor.Pos(103, 68, 80), new Anchor.Pos(97, 68, 80));
		assertEquals(1, hall.across().x(), 0.001);
		assertEquals(0, hall.across().z(), 0.001);
		net.minecraft.world.phys.Vec3 beside = new net.minecraft.world.phys.Vec3(100.5, 65, 80.5).subtract(hall.across().scale(Tutorial.PRACTICE_GAP));
		assertTrue(beside.x < 100.5 - hall.radius() * 2, "the outline must not overlap the real ring");
	}
}
