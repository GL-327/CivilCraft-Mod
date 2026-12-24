package com.civilcraft.mobs.boss.file;

import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import java.util.HashSet;
import java.util.Set;
import net.minecraft.server.level.ServerPlayer;

/** What a player has been shown and beaten, and whether they want the reading for bosses they have beaten. */
public final class BossPrefs {
	public static class Data {
		/** When on, a boss this player has already beaten is not read out to them. */
		public boolean skipBeaten = false;
		public Set<String> beaten = new HashSet<>();
		public Set<String> seen = new HashSet<>();
	}

	private static final ProfileKey<Data> KEY = ProfileKey.of("bossfiles", Data.class, Data::new);

	private BossPrefs() {
	}

	public static Data of(ServerPlayer player) {
		return Profiles.of(player).get(KEY);
	}

	public static void save(ServerPlayer player) {
		Profiles.of(player).markDirty();
	}

	/** Whether the reading is left out for this player: they asked for that and have beaten this boss. */
	public static boolean exempt(Data data, String id) {
		return data.skipBeaten && data.beaten.contains(id);
	}

	public static void seen(ServerPlayer player, String id) {
		if (of(player).seen.add(id)) {
			save(player);
		}
	}

	public static void beaten(ServerPlayer player, String id) {
		Data data = of(player);
		boolean changed = data.beaten.add(id);
		changed |= data.seen.add(id);
		if (changed) {
			save(player);
		}
	}

	public static Set<String> seenIds(ServerPlayer player) {
		return Set.copyOf(of(player).seen);
	}
}
