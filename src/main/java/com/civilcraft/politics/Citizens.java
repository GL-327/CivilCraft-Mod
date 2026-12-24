package com.civilcraft.politics;

import static com.civilcraft.politics.Government.DAY;
import static com.civilcraft.politics.Government.HOUR;

import com.civilcraft.core.config.Config;
import com.civilcraft.politics.State.Citizen;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.jspecify.annotations.Nullable;

/** Who has been around and for how long: playtime, last visit and the playerbase that election votes are counted against. */
final class Citizens {
	static final long ACTIVE_MS = 7 * DAY;
	static final long VOTER_PLAY_MS = 2 * HOUR;
	static final long VOTER_MEMBER_MS = 3 * DAY;
	/** A tick after a long stall must not hand out hours of playtime. */
	private static final long MAX_CREDIT_MS = 2 * 60 * 1000;

	private Citizens() {
	}

	static void join(UUID id, String name, long now) {
		State s = Government.state();
		Citizen citizen = s.citizens.computeIfAbsent(id, key -> {
			Citizen fresh = new Citizen();
			fresh.firstSeen = now;
			return fresh;
		});
		citizen.name = name;
		citizen.lastSeen = now;
		Government.save();
	}

	/** Credits playtime to everyone online since the last call. */
	static void tick(Collection<UUID> online, long now) {
		State s = Government.state();
		long credit = s.lastCitizenTick == 0 ? 0 : Math.clamp(now - s.lastCitizenTick, 0, MAX_CREDIT_MS);
		s.lastCitizenTick = now;
		for (UUID id : online) {
			Citizen citizen = s.citizens.get(id);
			if (citizen != null) {
				citizen.playMs += credit;
				citizen.lastSeen = now;
			}
		}
		Government.save();
	}

	static void seen(UUID id, long now) {
		Citizen citizen = Government.state().citizens.get(id);
		if (citizen != null) {
			citizen.lastSeen = now;
			Government.save();
		}
	}

	static boolean known(UUID id) {
		return Government.state().citizens.containsKey(id);
	}

	static String name(UUID id) {
		Npcs.Persona persona = Npcs.of(id);
		if (persona != null) {
			return persona.name();
		}
		Citizen citizen = Government.state().citizens.get(id);
		return citizen == null || citizen.name.isEmpty() ? id.toString().substring(0, 8) : citizen.name;
	}

	/** A known player by name, ignoring case, or null. */
	static @Nullable UUID byName(String name) {
		for (Map.Entry<UUID, Citizen> entry : Government.state().citizens.entrySet()) {
			if (entry.getValue().name.equalsIgnoreCase(name.trim())) {
				return entry.getKey();
			}
		}
		return null;
	}

	static long playMs(UUID id) {
		if (Npcs.is(id)) {
			return 0;
		}
		Citizen citizen = Government.state().citizens.get(id);
		return citizen == null ? 0 : citizen.playMs;
	}

	static long offlineFor(UUID id, long now) {
		if (Npcs.is(id)) {
			return 0;
		}
		Citizen citizen = Government.state().citizens.get(id);
		return citizen == null ? Long.MAX_VALUE : Math.max(0, now - citizen.lastSeen);
	}

	/** When the player was last on, or 0 for someone never seen. */
	static long lastSeen(UUID id) {
		if (Npcs.is(id)) {
			return Government.now();
		}
		Citizen citizen = Government.state().citizens.get(id);
		return citizen == null ? 0 : citizen.lastSeen;
	}

	static boolean canVote(UUID id, long now) {
		Citizen citizen = Government.state().citizens.get(id);
		return citizen != null && citizen.playMs >= VOTER_PLAY_MS && now - citizen.firstSeen >= VOTER_MEMBER_MS;
	}

	/** Players who logged in during the last 7 days. */
	static List<UUID> active(long now) {
		List<UUID> out = new ArrayList<>();
		for (Map.Entry<UUID, Citizen> entry : Government.state().citizens.entrySet()) {
			if (now - entry.getValue().lastSeen <= ACTIVE_MS) {
				out.add(entry.getKey());
			}
		}
		return out;
	}

	/** Never below 1 so thresholds stay meaningful on an empty server. */
	static int activeCount(long now) {
		return Math.max(1, active(now).size());
	}

	/** Players seen within the playerbase window (14 days by default). */
	static List<UUID> playerbase(long now) {
		long window = Config.get().electionPlayerbaseDays * DAY;
		List<UUID> out = new ArrayList<>();
		for (Map.Entry<UUID, Citizen> entry : Government.state().citizens.entrySet()) {
			if (now - entry.getValue().lastSeen <= window) {
				out.add(entry.getKey());
			}
		}
		return out;
	}

	static boolean inPlayerbase(UUID id, long now) {
		Citizen citizen = Government.state().citizens.get(id);
		return citizen != null && now - citizen.lastSeen <= Config.get().electionPlayerbaseDays * DAY;
	}

	/** The number a vote share is measured against. Never below 1, so an empty server divides safely. */
	static int playerbaseSize(long now) {
		return Math.max(1, playerbase(now).size());
	}
}
