package com.civilcraft.world.copies;

import com.civilcraft.research.Research;
import com.civilcraft.research.ResearchTree;
import com.civilcraft.stats.Stat;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * The Copies branch of the Research Tree: Ring Repair, then a section for each letter with one node for each copy. A node is
 * done once its copy's subject and thin point are found, its keeper is beaten and its four ores are brought back. Every node of
 * one letter on lines 1 to 10 opens the next section. The great lines, 11 and 12, open with their section and hold nothing up,
 * so a copy written there later never locks out somebody who had the section open. A letter with nothing built yet is passed
 * straight through, and a slot with nothing in it waits on nobody.
 */
public final class CopyResearch {
	/** What each copy's node asks of its four ores, by rank. */
	static final int[] ORES = {48, 24, 12, 4};
	/** The node for a desk of your own. */
	public static final String DESK_WORK = "copies_desk";
	private static final Stat[] STATS = {Stat.HEALTH, Stat.STRENGTH, Stat.DEFENSE, Stat.INTELLIGENCE};

	private CopyResearch() {
	}

	/** {@code copies_b3}: the node of one copy. */
	public static String nodeId(String label) {
		return "copies_" + label.toLowerCase(Locale.ROOT).replace('.', '_');
	}

	public static String nodeId(Copy copy) {
		return nodeId(copy.label);
	}

	/** {@code Section B}, or {@code The Bottom section}. */
	public static String sectionName(Letter letter) {
		return letter == Letter.BOTTOM ? "The Bottom section" : "Section " + letter.name();
	}

	/** The nodes a section waits for: every node on lines 1 to 10 of the nearest letter above that has any, or Ring Repair at the top. */
	static List<String> parents(Letter letter, List<Copy> all) {
		if (letter == Letter.BOTTOM) {
			return lastOfEachLine(all);
		}
		for (Letter above = letter.previous(); above != null; above = above.previous()) {
			Letter of = above;
			List<String> nodes = all.stream().filter(copy -> copy.letter == of && !copy.uncounted() && !copy.great()).map(CopyResearch::nodeId).toList();
			if (!nodes.isEmpty()) {
				return nodes;
			}
		}
		return List.of(Gates.KNOWS_HOW);
	}

	/** The Bottom waits on the end of every line, which is F on most and G on line 2: the copy of the deepest letter there is on each. */
	private static List<String> lastOfEachLine(List<Copy> all) {
		List<String> nodes = new ArrayList<>();
		for (int line = 1; line <= Copy.FIRST_LINES; line++) {
			Copy deepest = null;
			for (Copy copy : all) {
				if (copy.line == line && !copy.uncounted() && !copy.great() && (deepest == null || copy.letter.ordinal() > deepest.letter.ordinal())) {
					deepest = copy;
				}
			}
			if (deepest != null) {
				nodes.add(nodeId(deepest));
			}
		}
		return nodes.isEmpty() ? List.of(Gates.KNOWS_HOW) : nodes;
	}

	/** Whether a section is open to somebody: every node it waits for is researched. */
	public static boolean sectionOpen(ServerPlayer player, Letter letter) {
		return parents(letter, Copies.ALL).stream().allMatch(id -> Research.unlocked(player, id));
	}

	/** Whether this copy's node is done. */
	public static boolean done(ServerPlayer player, Copy copy) {
		return Research.unlocked(player, nodeId(copy));
	}

	/** The copies that have a node: everything on a line and the Bottom. */
	static List<Copy> withNodes() {
		return Copies.ALL.stream().filter(copy -> !copy.uncounted()).toList();
	}

	static void register() {
		Item[] icons = {Items.PAPER, Items.MAP, Items.FILLED_MAP, Items.WRITABLE_BOOK, Items.WRITTEN_BOOK, Items.KNOWLEDGE_BOOK, Items.ENCHANTED_BOOK, Items.NETHER_STAR};
		ResearchTree.addCopies(Gates.KNOWS_HOW, "Ring Repair", 1, Items.ENDER_EYE, "Learn how the rings went together. It opens section A of the copies.",
			List.of("branch_nexus"), Stat.SPEED, 3, "Section A of the copies, the parts of a ring, the Lab Finder and old tunnels on the map",
			List.of("ring_segment", "ring_cable", "ring_generator", "lab_finder"), "raw_kerrite", 24, "minecraft:redstone", 32);
		ResearchTree.addCopies(DESK_WORK, "Desk Work", 1, Items.COMPARATOR, "Wire a desk of your own. It sets a ring for whatever is on your file.",
			List.of(Gates.KNOWS_HOW), Stat.INTELLIGENCE, 4, "The Computer Desk, to carry a doorway to a base", List.of("computer_desk"),
			"minecraft:redstone", 64, "minecraft:glass_pane", 16, "ring_cable", 4);
		for (Copy copy : withNodes()) {
			List<String> opens = new ArrayList<>();
			Kit.entries().stream().filter(entry -> entry.copy() == copy && !entry.ore()).forEach(entry -> opens.add(entry.id()));
			List<Object> asks = new ArrayList<>();
			for (int rank = 0; rank < ORES.length && rank < copy.ores().size(); rank++) {
				asks.add(copy.ores().get(rank).rawId());
				asks.add(ORES[rank]);
			}
			int tier = 2 + copy.letter.ordinal();
			ResearchTree.addCopies(nodeId(copy), copy.title(), tier, icons[copy.letter.ordinal()], copy.paperwork(), parents(copy.letter, Copies.ALL),
				STATS[(copy.line + copy.letter.ordinal()) % STATS.length], 2 + copy.letter.ordinal(), "Everything made from the ore of " + copy.name, opens, asks.toArray());
			Research.deeds(nodeId(copy), List.of(
				new Research.Deed("Find its subject", player -> CopyLog.foundSubject(player, copy)),
				new Research.Deed("Beat its keeper", player -> CopyLog.hasBeaten(player, copy)),
				new Research.Deed("Find its thin point", player -> CopyLog.foundThinPoint(player, copy))));
		}
	}
}
