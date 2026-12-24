package com.civilcraft.world.copies;

import com.civilcraft.core.config.Config;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.function.Predicate;
import net.minecraft.server.level.ServerPlayer;
import org.jspecify.annotations.Nullable;

/**
 * Who may go where. A copy at the top of its line, A or the first that is built, opens with its section of The Copies. A copy
 * further down opens at a desk for somebody who has found the thin point in the copy above it on the line, has its section
 * researched and pays the price, which is mostly that upper copy's own ore. The Bottom opens with its section. 103.5 is only
 * ever slipped into. Nothing that can be bought opens anything: the thin point has to be found by the person themselves.
 */
public final class CopyAccess {
	public enum State {
		/** They may dial it. */
		OPEN,
		/** Everything is done but the price. */
		READY,
		LOCKED
	}

	/** One thing a locked copy still needs, and whether it is done. */
	public record Need(String text, boolean met) {
	}

	/** What the rules read from a player: copies opened to them, thin points found, which sections are researched and the testing switch. */
	record File(Set<String> open, Set<String> thin, Predicate<Letter> section, boolean toAll) {
	}

	private static final int[] PRICE = {16, 8, 4};
	private static final int CABLE = 32;

	private CopyAccess() {
	}

	static File file(ServerPlayer player) {
		CopyLog log = CopyLog.of(player);
		return new File(log.open, log.thin, letter -> CopyResearch.sectionOpen(player, letter), Config.get().copiesOpenToAll);
	}

	/** Every copy this person may dial, in order. */
	public static List<Copy> dialable(ServerPlayer player) {
		File file = file(player);
		return Copies.ALL.stream().filter(copy -> open(copy, file)).toList();
	}

	public static boolean open(ServerPlayer player, Copy copy) {
		return open(copy, file(player));
	}

	public static State state(ServerPlayer player, Copy copy) {
		return state(copy, file(player));
	}

	/** What a locked copy still needs, a line each. Nothing for an open one. */
	public static List<Need> needs(ServerPlayer player, Copy copy) {
		return needs(copy, file(player));
	}

	/** What opening this copy at a desk costs: the copy above's own ore and cable. Nothing for a copy that opens with research. */
	public static Cost price(Copy copy) {
		Cost cost = new Cost();
		Copy above = Copies.above(copy);
		if (above == null || copy.uncounted()) {
			return cost;
		}
		for (int rank = 0; rank < PRICE.length && rank < above.ores().size(); rank++) {
			cost.with(above.ores().get(rank).pureId(), PRICE[rank]);
		}
		return cost.with("minecraft:redstone", CABLE);
	}

	/** Opens a copy to somebody at a desk, taking the price. Null when it worked, otherwise why not. */
	public static @Nullable String dial(ServerPlayer player, Copy copy) {
		State state = state(player, copy);
		if (state == State.OPEN) {
			return "It is open to you already.";
		}
		if (state != State.READY) {
			return "Not everything it needs is done.";
		}
		if (!price(copy).take(player)) {
			return "You do not have all of the price.";
		}
		CopyLog.open(player, copy);
		return null;
	}

	/** Puts a copy on somebody's file with no price, for a doorway that may only dial a fixed list, such as the one in the Capitol. */
	public static void grant(ServerPlayer player, Copy copy) {
		CopyLog.open(player, copy);
	}

	// the rules

	/** Whether the admins have shut this copy, by its own label or by the number of its line. */
	static boolean closed(Copy copy, List<String> closed) {
		return closed.stream().map(String::strip).anyMatch(entry -> entry.equalsIgnoreCase(copy.label) || entry.equals(String.valueOf(copy.line)));
	}

	static boolean open(Copy copy, File file) {
		if (closed(copy, Config.get().closedCopies)) {
			return false;
		}
		if (file.toAll() || file.open().contains(copy.label)) {
			return true;
		}
		return !copy.uncounted() && Copies.above(copy) == null && file.section().test(copy.letter);
	}

	static State state(Copy copy, File file) {
		if (open(copy, file)) {
			return State.OPEN;
		}
		List<Need> needs = needs(copy, file);
		return !copy.uncounted() && Copies.above(copy) != null && needs.stream().allMatch(Need::met) ? State.READY : State.LOCKED;
	}

	static List<Need> needs(Copy copy, File file) {
		List<Need> needs = new ArrayList<>();
		if (open(copy, file)) {
			return needs;
		}
		if (closed(copy, Config.get().closedCopies)) {
			needs.add(new Need("This one is shut for now. What you have found there is kept.", false));
			return needs;
		}
		if (copy.uncounted()) {
			needs.add(new Need("Nothing opens it. Now and then a tunnel slips there.", false));
			return needs;
		}
		needs.add(new Need(CopyResearch.sectionName(copy.letter) + " researched", file.section().test(copy.letter)));
		Copy above = Copies.above(copy);
		if (above != null) {
			needs.add(new Need("The thin point in " + above.title() + " found", file.thin().contains(above.label)));
		}
		return needs;
	}
}
