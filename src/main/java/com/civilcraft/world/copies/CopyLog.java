package com.civilcraft.world.copies;

import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import java.util.LinkedHashSet;
import java.util.Set;
import net.minecraft.server.level.ServerPlayer;
import org.jspecify.annotations.Nullable;

/** What one person has done in the copies: which are open to them, whose keeper they have beaten and what they have found. Copies go by label. */
public final class CopyLog {
	static final ProfileKey<CopyLog> KEY = ProfileKey.of("copies_log", CopyLog.class, CopyLog::fresh);

	/** Copies opened to them at a desk or by a slip. A or the top of a line opens with its research instead, and is not kept here. */
	Set<String> open = new LinkedHashSet<>();
	/** Copies whose keeper they helped beat. */
	Set<String> beaten = new LinkedHashSet<>();
	/** Copies whose subject they have found. */
	Set<String> subjects = new LinkedHashSet<>();
	/** Copies whose thin point they have found, so a desk can dial the next one on the line. */
	Set<String> thin = new LinkedHashSet<>();
	/** Copies they have stood in. */
	Set<String> walked = new LinkedHashSet<>();
	/** Structures they have found, as {@code label:name}. */
	Set<String> found = new LinkedHashSet<>();
	/** Which names the sets are written in. 0 is the old numbers. */
	int names;
	/** Where they left the server world, so going home puts them back there. */
	@Nullable String homeWorld;
	double homeX;
	double homeY;
	double homeZ;
	/** Where they were when they logged out inside a copy. */
	@Nullable String away;
	double awayX;
	double awayY;
	double awayZ;

	private static CopyLog fresh() {
		CopyLog log = new CopyLog();
		log.names = Renames.NAMES;
		return log;
	}

	static CopyLog of(ServerPlayer player) {
		return Profiles.of(player).get(KEY);
	}

	static void changed(ServerPlayer player) {
		Profiles.of(player).markDirty();
	}

	/** Whether a tunnel or a desk will take them there. See {@link CopyAccess}. */
	public static boolean isOpen(ServerPlayer player, Copy copy) {
		return CopyAccess.open(player, copy);
	}

	public static boolean hasBeaten(ServerPlayer player, Copy copy) {
		return of(player).beaten.contains(copy.label);
	}

	public static boolean foundSubject(ServerPlayer player, Copy copy) {
		return of(player).subjects.contains(copy.label);
	}

	public static boolean foundThinPoint(ServerPlayer player, Copy copy) {
		return of(player).thin.contains(copy.label);
	}

	/** Puts a copy on their file as open. False when it was there already. */
	static boolean open(ServerPlayer player, Copy copy) {
		boolean fresh = of(player).open.add(copy.label);
		if (fresh) {
			changed(player);
		}
		return fresh;
	}

	/** Takes a copy away again, for admins. */
	static void close(ServerPlayer player, Copy copy) {
		CopyLog log = of(player);
		log.open.remove(copy.label);
		log.beaten.remove(copy.label);
		log.subjects.remove(copy.label);
		log.thin.remove(copy.label);
		changed(player);
	}

	/** Adds a copy to one of the sets. True when it was not there before. */
	static boolean note(ServerPlayer player, Set<String> set, Copy copy) {
		boolean fresh = set.add(copy.label);
		if (fresh) {
			changed(player);
		}
		return fresh;
	}

	/** The deepest copy they have stood in, or null. */
	public static @Nullable Copy deepest(ServerPlayer player) {
		Copy deepest = null;
		for (String label : of(player).walked) {
			Copy copy = Copies.byLabel(label);
			if (copy != null && (deepest == null || copy.index() > deepest.index())) {
				deepest = copy;
			}
		}
		return deepest;
	}

	public static int foundCount(ServerPlayer player) {
		return of(player).found.size();
	}
}
