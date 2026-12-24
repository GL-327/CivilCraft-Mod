package com.civilcraft.core.guide;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Sys;
import com.civilcraft.core.text.Txt;
import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.server.level.ServerPlayer;
import org.jspecify.annotations.Nullable;

/**
 * What changed, for players. {@code civilcraft/changelog.json} lists versions newest first. A player who last joined on an
 * older one gets the lines of what they missed a few seconds after joining, once. A player who has not been welcomed yet
 * just has the newest version noted, since for them it is not news.
 */
public final class Changelog {
	/** One thing that changed, for the page of {@code /news}. {@code command} is what to type to see it, without its slash, or empty. */
	public record Topic(String item, String title, String command, List<String> lines) {
	}

	/** {@code topics} is what the few lines in chat have no room for. A small version has none. */
	public record Entry(String id, List<String> lines, @Nullable List<Topic> topics) {
		public Entry(String id, List<String> lines) {
			this(id, lines, List.of());
		}
	}

	static final int MOST_ENTRIES = 3;
	static final int MOST_LINES = 5;
	private static List<Entry> entries = List.of();

	private Changelog() {
	}

	public static void init() {
		entries = read();
		ServerPlayerEvents.JOIN.register(player -> {
			// Read at once: the welcome sets this a moment later and would make every new player a veteran.
			boolean veteran = Guide.dataOf(player).welcomed;
			Tasks.later(100, () -> {
				if (!player.hasDisconnected()) {
					greet(player, veteran);
				}
			});
		});
	}

	/** Reads the changelog file again, for {@code /cca reload}. */
	public static void reload() {
		entries = read();
	}

	/** What the newest version that has a page of its own brought. */
	public static List<Topic> topics() {
		return entries.stream().map(Entry::topics).filter(topics -> topics != null && !topics.isEmpty()).findFirst().orElse(List.of());
	}

	static List<Entry> read() {
		try (InputStream in = Changelog.class.getResourceAsStream("/civilcraft/changelog.json")) {
			if (in != null) {
				List<Entry> loaded = new Gson().fromJson(new InputStreamReader(in, StandardCharsets.UTF_8), new TypeToken<List<Entry>>() { }.getType());
				return loaded == null ? List.of() : loaded;
			}
		} catch (IOException | RuntimeException e) {
			CivilCraft.LOGGER.warn("Could not read the changelog", e);
		}
		return List.of();
	}

	/** The versions a player who last saw {@code seen} has not read, newest first and no more than the most we show. */
	static List<Entry> unseen(List<Entry> all, @Nullable String seen) {
		List<Entry> out = new ArrayList<>();
		for (Entry entry : all) {
			if (entry.id().equals(seen)) {
				break;
			}
			out.add(entry);
			if (out.size() == MOST_ENTRIES || seen == null) {
				break;
			}
		}
		return out;
	}

	private static void greet(ServerPlayer player, boolean veteran) {
		if (entries.isEmpty()) {
			return;
		}
		Guide.Data data = Guide.dataOf(player);
		String newest = entries.get(0).id();
		if (newest.equals(data.changelog)) {
			return;
		}
		List<Entry> news = veteran ? unseen(entries, data.changelog) : List.of();
		data.changelog = newest;
		Profiles.of(player).markDirty();
		for (Entry entry : news) {
			Sys.say(player, "Changes in " + entry.id() + ".");
			for (String line : entry.lines().stream().limit(MOST_LINES).toList()) {
				Sys.say(player, line);
			}
			if (entry.topics() != null && !entry.topics().isEmpty()) {
				player.sendSystemMessage(Txt.of("&7Everything else that is new: &e/news").copy().withStyle(style -> style.withClickEvent(new ClickEvent.RunCommand("/news"))));
			}
		}
	}
}
