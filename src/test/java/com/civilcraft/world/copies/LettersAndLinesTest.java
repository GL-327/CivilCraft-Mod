package com.civilcraft.world.copies;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

/** The copies by letter and line: where the thirty old ones went, how strong each letter is, how old files move and who may go where. */
class LettersAndLinesTest {
	/** The copies built so far on the two great lines, 11 and 12. The other slots there are empty. */
	private static final Set<String> GREAT = Set.of("A11", "B11", "A12", "C11", "B12", "C12", "D11", "D12", "E11", "F11", "E12", "F12");

	/** The ten A copies, line by line. */
	private static final String[] A_ROW = {"The Morning", "Welcome To", "Low Tide", "Margin", "Pane", "Windowsill", "One Brick", "Outlook Fine",
		"Patchwork", "Please Hold"};

	/** Each older copy's name and where it goes. */
	private static final Map<String, String> DOC = new LinkedHashMap<>();

	static {
		String[][] rows = {
			{"The Twin", "Fairground", "Nursery"}, {"Village Again", "The Faller", "The Doors"}, {"Dry Sea", "Hanging Sea", "The Surface"},
			{"Blank", "Paper Dunes", "Negative"}, {"Left Hand", "True North", "Orrery"}, {"Overgrowth", "Bonewood", "The Seam"},
			{"The Steps", "Kiln", "Rust Sea"}, {"Every Season", "Stopped Storm", "Static"}, {"Worn Through", "Cold Fire", "Last Reading"},
			{"Saltglass", "Lung", "Almost Nothing"}};
		for (int line = 1; line <= rows.length; line++) {
			for (int i = 0; i < 3; i++) {
				DOC.put(rows[line - 1][i], "BCD".charAt(i) + String.valueOf(line));
			}
		}
	}

	@BeforeAll
	static void register() {
		Copies.reset();
		Copies.addAll(AllCopies.every());
	}

	@Test
	void theThirtyFillBCAndDAsTheDocLaysThemOut() {
		assertEquals(30, DOC.size());
		for (Map.Entry<String, String> row : DOC.entrySet()) {
			Copy copy = Copies.byLabel(row.getValue());
			assertNotNull(copy, row.getValue());
			assertEquals(row.getKey(), copy.name, row.getValue());
			assertEquals("copy_" + row.getValue().toLowerCase(), copy.path());
		}
		Copy between = Copies.byLabel("103.5");
		assertEquals("Between", between.name);
		assertEquals("copy_103_5", between.path());
		assertTrue(between.uncounted());
		Copy bottom = Copies.byLabel("Bottom");
		assertEquals("The Bottom", bottom.name);
		assertEquals("copy_bottom", bottom.path());
		assertEquals(Copies.all().getLast(), bottom, "the Bottom comes after the last letter of every line");
		for (int line = 1; line <= A_ROW.length; line++) {
			Copy a = Copies.at(Letter.A, line);
			assertNotNull(a, "A" + line);
			assertEquals(A_ROW[line - 1], a.name);
			assertEquals("a" + line, a.files(), "a new copy is filed under its label");
		}
		Copy leaflet = Copies.byLabel("1.5");
		assertEquals("The Leaflet", leaflet.name);
		assertEquals("copy_1_5", leaflet.path());
		assertTrue(leaflet.uncounted());
		assertEquals(Letter.A, leaflet.letter);
		assertEquals(63 + GREAT.size() + 1, Copies.all().size(), "the great ones and G2");
	}

	@Test
	void everyOldCopyKeepsItsNumberForItsSeedAndItsFilesSoItsGroundNeverChanges() {
		assertEquals(32, Renames.LABELS.size());
		Set<String> labels = new HashSet<>();
		for (Map.Entry<String, String> entry : Renames.LABELS.entrySet()) {
			Copy copy = Copies.byLabel(entry.getValue());
			assertNotNull(copy, entry.getValue());
			assertEquals(entry.getKey(), copy.files(), copy.label + " keeps its number for its files");
			assertEquals(entry.getKey().hashCode(), copy.files().hashCode(), copy.label + " keeps its seed");
			assertEquals(copy, Copies.byLabel(entry.getKey()), "the old number " + entry.getKey() + " still finds it");
			assertEquals(copy, Copies.byFiles(entry.getKey()));
			assertTrue(labels.add(entry.getValue()));
		}
		for (Map.Entry<String, String> row : DOC.entrySet()) {
			assertEquals(row.getValue(), Renames.label(Copies.byLabel(row.getValue()).files()), row.getKey());
		}
		assertEquals("a3", Renames.filedAs("A3"), "a copy that never had a number is filed under its label");
		assertEquals("1.5", Renames.filedAs("1.5"));
	}

	@Test
	void theOrderIsByLetterThenLine() {
		List<Copy> all = Copies.all();
		for (int i = 1; i < all.size(); i++) {
			assertTrue(all.get(i - 1).order() < all.get(i).order(), all.get(i - 1).label + " before " + all.get(i).label);
			assertEquals(i, all.get(i).index());
		}
		assertEquals("A1", all.getFirst().label);
	}

	@Test
	void eachLineRunsDownFromAToFAndStopsThere() {
		for (int line = 1; line <= Copy.FIRST_LINES; line++) {
			Copy a = Copies.at(Letter.A, line), b = Copies.at(Letter.B, line), c = Copies.at(Letter.C, line), d = Copies.at(Letter.D, line);
			assertNull(Copies.above(a), a.label + " is the top of its line");
			assertEquals(b, Copies.next(a));
			assertEquals(a, Copies.above(b));
			assertEquals(c, Copies.next(b));
			assertEquals(b, Copies.above(c));
			assertEquals(d, Copies.next(c));
			Copy e = Copies.at(Letter.E, line), f = Copies.at(Letter.F, line);
			assertEquals(e, Copies.next(d));
			assertEquals(d, Copies.above(e));
			assertEquals(f, Copies.next(e));
			if (line == 2) {
				assertEquals(Copies.byLabel("G2"), Copies.next(f), "line 2 runs on to G2, Valhalla");
				assertEquals(f, Copies.above(Copies.byLabel("G2")));
				assertNull(Copies.next(Copies.byLabel("G2")), "G2 is the last of line 2 and the Bottom waits on it");
				continue;
			}
			assertNull(Copies.next(f), f.label + " is the last of its line for now");
			assertTrue(f.last());
		}
		assertNull(Copies.next(Copies.byLabel("103.5")), "the copy off the lines is never next");
		assertNull(Copies.next(Copies.byLabel("1.5")), "nor is the tutorial's");
		assertNull(Copies.above(Copies.byLabel("Bottom")));
	}

	@Test
	void aLetterSetsTheStrengthOfEveryCopyInItAndTheLettersGetWorseDownTheLine() {
		Letter[] letters = Letter.values();
		for (int i = 1; i < letters.length; i++) {
			Letter above = letters[i - 1], here = letters[i];
			assertTrue(here.depth > above.depth, here + " is deeper");
			assertTrue(here.mobLevel > above.mobLevel, here + " has stronger creatures");
			assertTrue(here.power > above.power && here.made > above.made && here.made >= here.power, here + " makes stronger gear");
			assertTrue(here.warp >= above.warp, here + " is no less warped");
			assertTrue(here.tier >= above.tier && here.reading >= above.reading);
		}
		// Creatures climb slower than the gear does, or a plain one would hit harder than the keeper.
		assertTrue(Letter.B.mobLevel <= 14 && Letter.D.mobLevel >= 48 && Letter.BOTTOM.mobLevel <= 72, "levels");
		assertTrue(Letter.B.warp <= 46 && Letter.D.warp >= 94, "warp");
		assertTrue(Letter.B.power < 0.45 && Letter.D.power > 2.7, "gear");
		assertTrue(Letter.A.mobLevel < 8 && Letter.A.warp < 40, "A sits below the old copy 2");
		assertTrue(Letter.BOTTOM.warp <= 100 && Letter.F.warp <= 100);
		for (Copy copy : Copies.all()) {
			assertEquals(copy.letter.mobLevel, copy.mobLevel());
			assertEquals(copy.letter.power, copy.power());
			assertEquals(copy.letter.made, copy.made());
			assertEquals(copy.letter.warp, copy.warp());
			assertEquals(copy.letter.tier, copy.tier());
			assertEquals(copy.letter.depth, copy.depth());
		}
	}

	@Test
	void everyCopyHasOneLineOfPaperworkAndItKeepsToTheWritingRules() {
		for (Copy copy : Copies.all()) {
			String subject = copy.subject();
			assertFalse(subject.isBlank(), copy.label);
			assertFalse(subject.contains("\u2014") || subject.contains("\u2013"), copy.label + " has a dash");
			assertFalse(subject.contains(", and ") || subject.contains(", or "), copy.label + " has a comma before and");
			assertFalse(subject.endsWith("."), copy.label + " ends its own sentence");
		}
		assertEquals("Copy C-10. Subject: one breath, contractor not named.", Copies.byLabel("C10").paperwork());
		assertEquals("Copy 103.5. Subject: not on file.", Copies.byLabel("103.5").paperwork());
		assertTrue(Copies.byLabel("Bottom").paperwork().startsWith("The Bottom. Subject: "));
	}

	// saves

	@Test
	void oldNamesInAPlayersFileBecomeLabelsAndTheFirstCopyStaysOpen() {
		for (Map.Entry<String, String> entry : Renames.LABELS.entrySet()) {
			assertEquals(entry.getValue(), Renames.relabel(entry.getKey()));
			assertEquals(entry.getValue(), Renames.relabel(entry.getValue()), "a label stays as it is");
		}
		CopyLog log = new CopyLog();
		log.open.addAll(List.of("3", "103.5"));
		log.beaten.add("2");
		log.walked.addAll(List.of("2", "3", "124"));
		log.found.add("13:Reading Room");
		log.away = "57";
		Renames.relabel(log);
		assertEquals(Set.of("B1", "B5", "103.5"), log.open);
		assertEquals(Set.of("B1"), log.beaten);
		assertEquals(Set.of("B1", "B5", "Bottom"), log.walked);
		assertEquals(Set.of("B4:Reading Room"), log.found);
		assertEquals("C1", log.away);
		assertEquals(Renames.NAMES, log.names);
	}

	@Test
	void oldResearchStepsBecomeTheNodesOfTheirThreeCopies() {
		assertEquals(List.of("2", "3", "4"), Renames.oldStep("copies_2"));
		assertEquals(List.of("124"), Renames.oldStep("copies_12"));
		assertEquals(List.of(), Renames.oldStep("copies_1"));
		assertEquals(List.of(), Renames.oldStep("copies_b3"));
		assertEquals(Set.of("branch_nexus", "copies_1", "copies_b1", "copies_b5", "copies_b6", "copies_d1", "copies_d7", "copies_d4", "copies_bottom"),
			Renames.research(Set.of("branch_nexus", "copies_1", "copies_2", "copies_9", "copies_12")));
		Set<String> every = new HashSet<>();
		for (int step = 2; step <= 12; step++) {
			every.addAll(Renames.research(Set.of("copies_" + step)));
		}
		assertEquals(31, every.size(), "the eleven old steps cover every counted copy once");
		Map<String, Integer> moved = Renames.handIns(Map.of("copies_3|raw_salt", 5, "mine_1|coal", 2), Map.of("raw_salt", "B3"));
		assertEquals(Map.of("copies_b3|raw_salt", 5, "mine_1|coal", 2), moved);
	}

	@Test
	void theWorldsFoldersMoveOnceAfterABackupAndNothingElseIsTouched(@TempDir Path world) throws IOException {
		Path dimensions = world.resolve("dimensions").resolve("civilcraft");
		for (String folder : List.of("copy_2", "copy_13", "copy_103_5", "copy_124", "rift_9")) {
			Files.createDirectories(dimensions.resolve(folder).resolve("region"));
			Files.writeString(dimensions.resolve(folder).resolve("region").resolve("r.0.0.mca"), folder, StandardCharsets.UTF_8);
		}
		Files.createDirectories(world.resolve("civilcraft"));
		Files.writeString(world.resolve("civilcraft").resolve("copies.json"), "{}", StandardCharsets.UTF_8);
		Renames.backup(world, dimensions);
		assertTrue(Files.isRegularFile(world.resolve(Renames.BACKUP).resolve("copies.json")));
		assertEquals("copy_13", Files.readString(world.resolve(Renames.BACKUP).resolve("copy_13").resolve("region").resolve("r.0.0.mca")));
		List<String> moved = Renames.moveFolders(dimensions);
		assertEquals(Set.of("2", "13", "124"), Set.copyOf(moved));
		assertEquals("copy_13", Files.readString(dimensions.resolve("copy_b4").resolve("region").resolve("r.0.0.mca")), "the ground moved whole");
		assertTrue(Files.isDirectory(dimensions.resolve("copy_b1")));
		assertTrue(Files.isDirectory(dimensions.resolve("copy_bottom")));
		assertTrue(Files.isDirectory(dimensions.resolve("copy_103_5")), "103.5 keeps its folder");
		assertTrue(Files.isDirectory(dimensions.resolve("rift_9")));
		assertFalse(Files.exists(dimensions.resolve("copy_2")));
		assertEquals(List.of(), Renames.moveFolders(dimensions), "nothing moves twice");
		for (String number : Renames.LABELS.keySet()) {
			assertEquals(Copies.byLabel(number).path(), Renames.newFolder(number), "a moved folder is the one the copy opens");
		}
	}

	// who may go where

	private static CopyAccess.File file(Set<String> open, Set<String> thin, Set<Letter> sections) {
		return new CopyAccess.File(open, thin, sections::contains, false);
	}

	@Test
	void theTopOfALineOpensWithItsSectionAndTheRestWithTheThinPointAboveThemAndAPrice() {
		Copy a3 = Copies.byLabel("A3"), b3 = Copies.byLabel("B3"), c3 = Copies.byLabel("C3"), d3 = Copies.byLabel("D3");
		assertFalse(CopyAccess.open(a3, file(Set.of(), Set.of(), Set.of())));
		assertTrue(CopyAccess.open(a3, file(Set.of(), Set.of(), Set.of(Letter.A))), "A is the top of its line");
		assertFalse(CopyAccess.open(b3, file(Set.of(), Set.of(), Set.of(Letter.A, Letter.B))), "B now waits on the thin point in A");
		assertEquals(CopyAccess.State.READY, CopyAccess.state(b3, file(Set.of(), Set.of("A3"), Set.of(Letter.B))));
		assertFalse(CopyAccess.open(c3, file(Set.of(), Set.of(), Set.of(Letter.B, Letter.C))), "C never opens with research alone");
		assertEquals(CopyAccess.State.LOCKED, CopyAccess.state(c3, file(Set.of(), Set.of(), Set.of(Letter.C))));
		assertEquals(CopyAccess.State.LOCKED, CopyAccess.state(c3, file(Set.of(), Set.of("B3"), Set.of())), "the section has to be open too");
		assertEquals(CopyAccess.State.LOCKED, CopyAccess.state(c3, file(Set.of(), Set.of("B4"), Set.of(Letter.C))), "the thin point has to be the one above it");
		assertEquals(CopyAccess.State.READY, CopyAccess.state(c3, file(Set.of(), Set.of("B3"), Set.of(Letter.C))));
		List<CopyAccess.Need> needs = CopyAccess.needs(c3, file(Set.of(), Set.of("B3"), Set.of()));
		assertEquals(2, needs.size());
		assertFalse(needs.get(0).met());
		assertTrue(needs.get(1).met() && needs.get(1).text().contains(b3.title()));
		assertEquals(CopyAccess.State.OPEN, CopyAccess.state(c3, file(Set.of("C3"), Set.of(), Set.of())));
		assertEquals(List.of(), CopyAccess.needs(c3, file(Set.of("C3"), Set.of(), Set.of())));
		assertEquals(CopyAccess.State.LOCKED, CopyAccess.state(d3, file(Set.of("C3"), Set.of("B3"), Set.of(Letter.C, Letter.D))), "D waits on the thin point in C");
	}

	@Test
	void thePriceIsMostlyTheOreOfTheCopyAbove() {
		Copy b3 = Copies.byLabel("B3");
		if (b3.ores().isEmpty()) {
			for (int rank = 0; rank < 4; rank++) {
				b3.ore(new Copy.Ore("test_" + rank, "Test " + rank, 0, 64, 1, 4, rank));
			}
		}
		Map<String, Integer> price = CopyAccess.price(Copies.byLabel("C3")).items();
		for (int rank = 0; rank < 3; rank++) {
			assertTrue(price.containsKey(b3.ores().get(rank).pureId()), "rank " + rank);
		}
		assertEquals(4, price.size());
		assertTrue(CopyAccess.price(Copies.byLabel("A3")).isEmpty(), "the top of a line costs nothing at a desk");
		assertFalse(CopyAccess.price(b3).isEmpty());
		assertTrue(CopyAccess.price(Copies.byLabel("1.5")).isEmpty());
		assertTrue(CopyAccess.price(Copies.byLabel("103.5")).isEmpty());
	}

	@Test
	void theCopyOffTheLinesOnlyOpensBySlippingAndTheBottomWithItsSection() {
		Copy between = Copies.byLabel("103.5"), bottom = Copies.byLabel("Bottom");
		Set<Letter> all = Set.of(Letter.values());
		assertFalse(CopyAccess.open(between, file(Set.of(), Set.of(), all)));
		assertEquals(CopyAccess.State.LOCKED, CopyAccess.state(between, file(Set.of(), Set.of(), all)));
		assertTrue(CopyAccess.open(between, file(Set.of("103.5"), Set.of(), Set.of())));
		assertFalse(CopyAccess.open(bottom, file(Set.of(), Set.of(), Set.of(Letter.D))));
		assertTrue(CopyAccess.open(bottom, file(Set.of(), Set.of(), Set.of(Letter.BOTTOM))));
		assertTrue(Trips.slips(Copies.byLabel("C4"), Copies.byLabel("D4"), between), "a walk down into D can slip");
		assertFalse(Trips.slips(Copies.byLabel("B4"), Copies.byLabel("C4"), between));
		assertFalse(Trips.slips(Copies.byLabel("C5"), Copies.byLabel("D4"), between), "only down its own line");
	}

	@Test
	void aSectionWaitsOnEveryNodeOfTheLetterAboveThatHasAny() {
		List<Copy> all = Copies.all();
		assertEquals(List.of(Gates.KNOWS_HOW), CopyResearch.parents(Letter.A, all));
		List<String> b = CopyResearch.parents(Letter.B, all);
		assertEquals(10, b.size(), "B waits on every node of A");
		assertTrue(b.contains("copies_a1") && b.contains("copies_a10"));
		List<String> c = CopyResearch.parents(Letter.C, all);
		assertEquals(10, c.size());
		assertTrue(c.contains("copies_b1") && c.contains("copies_b10"));
		assertTrue(CopyResearch.parents(Letter.E, all).contains("copies_d10"));
		assertEquals(10, CopyResearch.parents(Letter.BOTTOM, all).size(), "the Bottom waits on F");
		assertTrue(CopyResearch.parents(Letter.BOTTOM, all).contains("copies_f10"));
		assertEquals(61 + GREAT.size() + 1, CopyResearch.withNodes().size(), "every copy on a line and the Bottom has a node");
		assertEquals("copies_103_5", CopyResearch.nodeId("103.5"));
	}

	// twelve lines

	/** A copy with nothing in it, to stand in a slot that is empty today. */
	private static final class Stub extends Copy {
		Stub(Letter letter, int line) {
			super(letter, line, "Stub " + letter + line, 0);
		}

		@Override
		public String subject() {
			return "one stub";
		}

		@Override
		protected void content(Kit kit) {
		}

		@Override
		public com.civilcraft.world.copies.land.Land land(long seed, com.civilcraft.world.copies.land.Ground original) {
			return null;
		}

		@Override
		public List<String> biomes() {
			return List.of();
		}

		@Override
		public CopyBoss boss(net.minecraft.server.level.ServerLevel level, net.minecraft.world.phys.Vec3 centre, int participants) {
			return null;
		}

		@Override
		public String bossPlace() {
			return "";
		}

		@Override
		public String arrival() {
			return "";
		}

		@Override
		public List<String> rock() {
			return List.of();
		}
	}

	@Test
	void thereAreTwelveLinesAndTheTwoGreatOnesAreStoneAndTheDay() {
		assertEquals(12, Copy.LINES);
		assertEquals(10, Copy.FIRST_LINES);
		assertEquals("Signal", Copies.lineName(10));
		assertEquals("Stone", Copies.lineName(11));
		assertEquals("The Day", Copies.lineName(12));
		assertEquals("", Copies.lineName(13));
		for (int line = 1; line <= Copy.LINES; line++) {
			assertFalse(Copies.lineName(line).isEmpty(), "line " + line + " has a name");
		}
		Copy b11 = new Stub(Letter.B, 11), f12 = new Stub(Letter.F, 12);
		assertEquals("B11", b11.label);
		assertEquals("copy_f12", f12.path());
		assertEquals("Copy F-12. Subject: one stub.", f12.paperwork());
		assertTrue(b11.great() && f12.great());
		assertFalse(Copies.byLabel("A10").great());
		assertThrows(IllegalArgumentException.class, () -> new Stub(Letter.A, 13));
		assertThrows(IllegalArgumentException.class, () -> new Stub(Letter.A, 0));
		for (Letter letter : Letter.values()) {
			if (letter != Letter.BOTTOM) {
				for (int line = 11; line <= 12; line++) {
					assertEquals(GREAT.contains(letter.name() + line), Copies.at(letter, line) != null, letter.name() + line);
				}
			}
		}
	}

	@Test
	void aGreatLineRunsAToFAndEndsLikeTheRest() {
		// Only stand-ins on line 11, so the gap at B stays a gap however many of the real ones are built.
		List<Copy> all = new java.util.ArrayList<>(Copies.all().stream().filter(copy -> copy.line <= 10).toList());
		Copy a11 = new Stub(Letter.A, 11), c11 = new Stub(Letter.C, 11), f11 = new Stub(Letter.F, 11), a12 = new Stub(Letter.A, 12);
		all.addAll(List.of(a11, c11, f11, a12));
		assertEquals(c11, Copies.next(a11, all), "an empty B11 is passed over until it is built");
		assertEquals(f11, Copies.next(c11, all));
		assertNull(Copies.next(f11, all), "F11 is the last, so its way on is The Bottom");
		assertEquals(c11, Copies.above(f11, all));
		assertNull(Copies.next(a12, all));
		assertNull(Copies.above(a11, all));
		assertNull(Copies.next(Copies.byLabel("F10"), all), "line 10 never runs on into line 11");
	}

	@Test
	void emptySlotsAndTheGreatLinesNeverHoldUpASection() {
		List<Copy> all = Copies.all();
		List<String> b = CopyResearch.parents(Letter.B, all), c = CopyResearch.parents(Letter.C, all), bottom = CopyResearch.parents(Letter.BOTTOM, all);
		List<Copy> more = new java.util.ArrayList<>(all);
		for (Letter letter : List.of(Letter.A, Letter.B, Letter.E, Letter.F)) {
			more.add(new Stub(letter, 11));
			more.add(new Stub(letter, 12));
		}
		assertEquals(b, CopyResearch.parents(Letter.B, more), "somebody with all ten A nodes still opens B, whatever is built on lines 11 and 12");
		assertEquals(c, CopyResearch.parents(Letter.C, more));
		assertEquals(bottom, CopyResearch.parents(Letter.BOTTOM, more), "E and F hold only great copies here, so they are passed straight through");
		assertFalse(CopyResearch.parents(Letter.BOTTOM, more).contains("copies_f11"));
		assertEquals(List.of(Gates.KNOWS_HOW), CopyResearch.parents(Letter.A, more), "A11 opens with section A, like A1");
		for (Letter letter : Letter.values()) {
			for (String node : CopyResearch.parents(letter, more)) {
				assertFalse(node.endsWith("11") || node.endsWith("12"), letter + " waits on " + node);
			}
		}
	}

	@Test
	void lineTwoRunsOnToGAndEveryOtherLineStillEndsAtF() {
		List<Copy> all = new java.util.ArrayList<>(Copies.all());
		all.removeIf(copy -> copy.letter == Letter.G);
		Copy f2 = Copies.byLabel("F2"), g2 = new Stub(Letter.G, 2);
		all.add(g2);
		assertEquals(g2, Copies.next(f2, all), "F2 leads to G2");
		assertEquals(f2, Copies.above(g2, all));
		assertNull(Copies.next(g2, all), "G2 is the last of line 2, so its way on is The Bottom");
		assertNull(Copies.next(Copies.byLabel("F3"), all), "line 3 still ends at F");
		assertTrue(Copies.at(Letter.G, 1) == null && Copies.at(Letter.G, 3) == null, "the other G slots are empty");
		List<String> bottom = CopyResearch.parents(Letter.BOTTOM, all);
		assertEquals(10, bottom.size());
		assertTrue(bottom.contains("copies_g2") && !bottom.contains("copies_f2"), "line 2 ends at G2");
		assertTrue(bottom.contains("copies_f1") && bottom.contains("copies_f10"), "the rest end at F");
		assertEquals(10, CopyResearch.parents(Letter.G, all).size(), "section G waits on all of F");
		assertTrue(CopyResearch.parents(Letter.G, all).contains("copies_f2"));
		CopyAccess.File got = file(Set.of(), Set.of("F2"), Set.of(Letter.G));
		assertEquals(CopyAccess.State.READY, CopyAccess.state(g2, got), "the thin point in F2 and section G open it at a desk");
		assertEquals(CopyAccess.State.LOCKED, CopyAccess.state(g2, file(Set.of(), Set.of(), Set.of(Letter.G))), "G2 wants the thin point in F2");
		assertEquals("G2", g2.label);
		assertEquals("Copy G-2. Subject: one stub.", g2.paperwork());
		assertTrue(Letter.G.depth > Letter.F.depth && Letter.G.depth < Letter.BOTTOM.depth);
	}

	@Test
	void aCopyAsksForNoTallerWorldThanItCanBeGiven() throws IOException {
		int seen = 0;
		try (java.util.stream.Stream<Path> files = Files.list(Path.of("src/main/resources/data/civilcraft/dimension_type/copies"))) {
			for (Path file : files.filter(path -> path.toString().endsWith(".json")).toList()) {
				com.google.gson.JsonObject type = com.google.gson.JsonParser.parseString(Files.readString(file, StandardCharsets.UTF_8)).getAsJsonObject();
				int height = type.get("height").getAsInt(), minY = type.get("min_y").getAsInt();
				assertEquals(height, type.get("logical_height").getAsInt(), file.toString());
				assertTrue(height == CopyPrep.USUAL_HEIGHT || minY == -64 && height % 16 == 0 && height > CopyPrep.USUAL_HEIGHT && height <= CopyPrep.TALLEST,
					file + " asks for y " + minY + " and " + height + " high");
				seen++;
			}
		}
		assertTrue(seen >= 40, "every copy's world was read");
	}

	// finding

	@Test
	void theChipReadsThinNearAThinPointAndVeryThinCloseToIt() {
		assertEquals("", Finds.chip(Finds.THIN + 1));
		assertTrue(Finds.chip(Finds.THIN).contains("thin"));
		assertTrue(Finds.chip(Finds.VERY_THIN).contains("very thin"));
		assertTrue(Finds.reached(10.5, 70, 0.5, new net.minecraft.core.BlockPos(0, 64, 0)));
		assertFalse(Finds.reached(30.5, 70, 0.5, new net.minecraft.core.BlockPos(0, 64, 0)));
		assertFalse(Finds.reached(0.5, 90, 0.5, new net.minecraft.core.BlockPos(0, 64, 0)), "not from far above");
	}

	@Test
	void copykitKnowsTheSameOldNumbers() throws IOException {
		String kit = Files.readString(Path.of("tools/copykit.py"), StandardCharsets.UTF_8);
		Matcher pairs = Pattern.compile("'([0-9.]+)': '([A-Za-z0-9.]+)'").matcher(kit.substring(kit.indexOf("LABELS = {")));
		Map<String, String> found = new LinkedHashMap<>();
		while (pairs.find() && found.size() < Renames.LABELS.size()) {
			found.put(pairs.group(1), pairs.group(2));
		}
		assertEquals(Renames.LABELS, found);
		Matcher lines = Pattern.compile("(\\d+): '([A-Za-z ]+)'").matcher(kit.substring(kit.indexOf("LINES = {"), kit.indexOf("}", kit.indexOf("LINES = {"))));
		int count = 0;
		while (lines.find()) {
			assertEquals(Copies.lineName(Integer.parseInt(lines.group(1))), lines.group(2), "line " + lines.group(1));
			count++;
		}
		assertEquals(Copy.LINES, count, "copykit knows all twelve lines");
	}
}
