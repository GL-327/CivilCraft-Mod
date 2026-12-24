package com.civilcraft.politics;

import static com.civilcraft.politics.Government.DAY;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.random.RandomGenerator;
import org.jspecify.annotations.Nullable;

/**
 * The MFLUX clerk: the rules that settle the dull cases so a government never waits on an admin. Pure functions on plain
 * values, so they can be tested with any clock. Every number here is a plain constant on purpose.
 */
final class Clerk {
	/** A candidate who has not logged in for this long is skipped at the count. */
	static final long AWAY_MS = 7 * DAY;
	/** An officeholder or party leader gone this long has left: the seat falls vacant. */
	static final long LEFT_MS = 14 * DAY;
	/** A party whose members have all been gone this long is dissolved. */
	static final long GHOST_PARTY_MS = 45 * DAY;
	/** A vacant seat waits this long for an election before the clerk fills it. */
	static final long VACANCY_GRACE_MS = DAY;

	/** A candidate with the votes counted so far: players behind them and villagers who happened to pick them. */
	record Entrant(UUID id, int playerVotes, int villagerVotes, long playMs, long lastSeen) {
		Entrant withVillagers(int villagers) {
			return new Entrant(id, playerVotes, villagers, playMs, lastSeen);
		}
	}

	/** A citizen the clerk could seat. The caller has already checked they are allowed to hold office. */
	record Member(UUID id, long playMs, long lastSeen) {
	}

	/** How a race was settled, for the notice. */
	enum How {
		NONE("Nobody stood."),
		UNOPPOSED("Unopposed."),
		ELECTED("Elected."),
		MAJORITY("More than half of all players voted for them."),
		SCORE("Won on players and villagers together."),
		TIE_BREAK("Tied on score, decided by player votes, then playtime.");

		final String note;

		How(String note) {
			this.note = note;
		}
	}

	/** Candidates best first, and how the first was found. */
	record Race(List<Entrant> ranked, How how) {
		@Nullable UUID winner() {
			return ranked.isEmpty() ? null : ranked.get(0).id();
		}

		@Nullable UUID runnerUp() {
			return ranked.size() < 2 ? null : ranked.get(1).id();
		}
	}

	private Clerk() {
	}

	static boolean away(long lastSeen, long now) {
		return now - lastSeen > AWAY_MS;
	}

	static boolean left(long lastSeen, long now) {
		return now - lastSeen > LEFT_MS;
	}

	static boolean vacancyDue(long since, long now) {
		return now - since >= VACANCY_GRACE_MS;
	}

	/** Highest score first. Ties go to player votes, then playtime, then the lower id so it is always the same answer. */
	static Comparator<Entrant> order(int playerbase, int villagers) {
		return Comparator.<Entrant>comparingLong(e -> -score(e, playerbase, villagers))
			.thenComparingInt(e -> -e.playerVotes())
			.thenComparingLong(e -> -e.playMs())
			.thenComparing(Entrant::id);
	}

	/**
	 * Player share plus villager share, scaled by playerbase times villagers so two scores compare exactly with no
	 * rounding. With no villagers the second share is nothing.
	 */
	static long score(Entrant entrant, int playerbase, int villagers) {
		long total = Math.max(1, villagers);
		return entrant.playerVotes() * total + entrant.villagerVotes() * (long) playerbase;
	}

	/** True when this candidate has the votes of more than half of all players. */
	static boolean majority(Entrant entrant, int playerbase) {
		return entrant.playerVotes() * 2L > playerbase;
	}

	/** Each villager picks one of the candidates at random. */
	static Map<UUID, Integer> villagerVotes(Collection<UUID> candidates, int villagers, RandomGenerator random) {
		Map<UUID, Integer> out = new HashMap<>();
		List<UUID> ids = new ArrayList<>(candidates);
		ids.sort(Comparator.naturalOrder());
		if (ids.isEmpty()) {
			return out;
		}
		for (int i = 0; i < villagers; i++) {
			out.merge(ids.get(random.nextInt(ids.size())), 1, Integer::sum);
		}
		return out;
	}

	/**
	 * Ranks a race. More than half the playerbase behind one candidate wins outright whatever the villagers did.
	 * Otherwise the best combined score wins. A lone candidate wins unopposed.
	 */
	static Race rank(Collection<Entrant> entrants, int playerbase, int villagers) {
		List<Entrant> ranked = new ArrayList<>(entrants);
		ranked.sort(order(playerbase, villagers));
		if (ranked.isEmpty()) {
			return new Race(ranked, How.NONE);
		}
		if (ranked.size() == 1) {
			return new Race(ranked, How.UNOPPOSED);
		}
		Entrant leader = ranked.stream().filter(e -> majority(e, playerbase)).findFirst().orElse(null);
		if (leader != null) {
			ranked.remove(leader);
			ranked.addFirst(leader);
			return new Race(ranked, How.MAJORITY);
		}
		boolean tied = score(ranked.get(0), playerbase, villagers) == score(ranked.get(1), playerbase, villagers);
		return new Race(ranked, tied ? How.TIE_BREAK : How.SCORE);
	}

	/**
	 * Settles one office. Candidates who have been away for a week are skipped, then the villagers vote at random
	 * among the rest and the race is ranked against the playerbase.
	 */
	static Race count(Collection<Entrant> entrants, int playerbase, int villagers, RandomGenerator random, long now) {
		List<Entrant> standing = new ArrayList<>();
		for (Entrant entrant : entrants) {
			if (!away(entrant.lastSeen(), now)) {
				standing.add(entrant);
			}
		}
		Map<UUID, Integer> picks = villagerVotes(standing.stream().map(Entrant::id).toList(), villagers, random);
		List<Entrant> withVillagers = new ArrayList<>();
		for (Entrant entrant : standing) {
			withVillagers.add(entrant.withVillagers(picks.getOrDefault(entrant.id(), 0)));
		}
		return rank(withVillagers, playerbase, villagers);
	}

	/** The longest-played citizen seen this week who is not in {@code except}, or null. */
	static @Nullable UUID appoint(Collection<Member> pool, Set<UUID> except, long now) {
		return pool.stream()
			.filter(m -> !except.contains(m.id()) && !away(m.lastSeen(), now))
			.min(Comparator.<Member>comparingLong(m -> -m.playMs()).thenComparing(Member::id))
			.map(Member::id)
			.orElse(null);
	}

	/** A party leader who has gone passes the lead to the longest-played member seen this week, or null if there is nobody. */
	static @Nullable UUID heir(Collection<Member> members, UUID leader, long now) {
		return appoint(members, Set.of(leader), now);
	}

	/** True when nobody in the party has been seen for 45 days. */
	static boolean ghostParty(Collection<Member> members, long now) {
		return members.stream().allMatch(m -> now - m.lastSeen() > GHOST_PARTY_MS);
	}
}
