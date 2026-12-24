package com.civilcraft.faction;

import java.util.Collection;
import java.util.UUID;
import java.util.function.ToIntFunction;

/** The numbers of a faction, with no server in them. */
public final class FactionRules {
	/** How many a faction holds to begin with. Perks add more. */
	public static final int BASE_MEMBERS = 3;
	/** The average file level that earns a pick, and every multiple of it. */
	public static final int MARK = 20;
	/** How much more research costs for each member past the first. */
	public static final double COST_PER_MEMBER = 0.15;
	public static final int REJOIN_DAYS = 3;

	private FactionRules() {
	}

	/** How many of a faction of this size must say yes before somebody gets in: three quarters, rounded up. */
	public static int needed(int size) {
		return Math.max(1, (3 * size + 3) / 4);
	}

	/** How many a faction holds with these picks. */
	public static int capacity(int slotPicks) {
		return BASE_MEMBERS + Math.max(0, slotPicks);
	}

	/** The marks an average file level has passed. */
	public static int marksFor(double average) {
		return average < MARK ? 0 : (int) Math.floor(average / MARK);
	}

	/** The marks after the average moves: they only go up, so a pick is kept when the average drops and the next one waits for a new mark. */
	public static int advance(int reached, double average) {
		return Math.max(reached, marksFor(average));
	}

	/** Picks that have been earned and not yet taken. */
	public static int pending(int reached, int picked) {
		return Math.max(0, reached - picked);
	}

	public static double average(Collection<UUID> members, ToIntFunction<UUID> level) {
		return members.isEmpty() ? 0 : members.stream().mapToInt(level).average().orElse(0);
	}

	/** What research costs a faction of this many against one player alone. */
	public static double costFactor(int members) {
		return 1 + COST_PER_MEMBER * Math.max(0, members - 1);
	}

	/** Whether one may use what the other owns: the same person, or two members of one faction. */
	public static boolean mayShare(UUID user, UUID owner, java.util.function.Function<UUID, Faction> factionOf) {
		if (user.equals(owner)) {
			return true;
		}
		Faction faction = factionOf.apply(user);
		return faction != null && faction.has(owner);
	}
}
