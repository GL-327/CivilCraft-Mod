package com.civilcraft.issue;

import com.civilcraft.mixin.CommandBoxAccessor;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.server.level.ServerPlayer;

/**
 * The last commands each player typed, kept in memory so an {@code /issue} report can show what they ran just before it. Forgotten
 * when the player leaves. Private messages are never kept, not even the command name.
 */
public final class CommandLog {
	static final int KEEP = 10;
	/** A command with one of these words in it is private, wherever it sits, as with {@code /execute ... run msg}. */
	private static final Set<String> PRIVATE_WORDS = Set.of("msg", "tell", "w", "r", "whisper", "reply", "pm", "dm", "teammsg", "tm");
	/** Commands whose first word is private talk, or the report itself. */
	private static final Set<String> PRIVATE_ROOTS = Set.of("issue", "issuelog");
	private static final Map<UUID, Deque<String>> LAST = new HashMap<>();

	private CommandLog() {
	}

	public static void init() {
		ServerPlayerEvents.LEAVE.register(player -> forget(player.getUUID()));
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> LAST.clear());
	}

	/** Remembers a command the player just typed, as the listener gets it: without its slash. */
	public static void typed(ServerPlayer player, String command) {
		if (!keepable(command) || !known(player, command)) {
			return;
		}
		Deque<String> last = LAST.computeIfAbsent(player.getUUID(), id -> new ArrayDeque<>());
		last.addLast("/" + command.strip());
		while (last.size() > KEEP) {
			last.removeFirst();
		}
	}

	/** The commands a player typed, oldest first, at most {@link #KEEP}. */
	public static List<String> recent(UUID player) {
		return new ArrayList<>(LAST.getOrDefault(player, new ArrayDeque<>()));
	}

	public static void forget(UUID player) {
		LAST.remove(player);
	}

	/** Whether the server has such a command. What it does not know may be anything, a password typed in the wrong place included. */
	private static boolean known(ServerPlayer player, String command) {
		String root = command.strip().split("\\s+", 2)[0];
		Object box = player.level().getServer().getCommands().suggestionBox();
		return ((CommandBoxAccessor) box).civilcraft$dispatcher().getRoot().getChild(root) != null;
	}

	static boolean keepable(String command) {
		String[] words = command.strip().toLowerCase(Locale.ROOT).split("\\s+");
		if (words.length == 0 || words[0].isEmpty()) {
			return false;
		}
		String root = words[0];
		int colon = root.indexOf(':');
		if (colon >= 0) {
			root = root.substring(colon + 1);
		}
		if (PRIVATE_ROOTS.contains(root)) {
			return false;
		}
		for (String word : words) {
			if (PRIVATE_WORDS.contains(word)) {
				return false;
			}
		}
		return true;
	}
}
