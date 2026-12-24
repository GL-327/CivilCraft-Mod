package com.civilcraft.mobs.boss.file;

import com.civilcraft.core.config.Config;
import com.civilcraft.core.text.Txt;
import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.vfx.Billboard;
import com.civilcraft.vfx.Sfx;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.function.Supplier;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The chip reading a boss's file out to the players in the fight. The boss holds still and cannot be hurt while it runs. The
 * name and the records line come first, then each thing the boss does, one at a time, with a sound and a board beside it.
 * A player who sneaks stops hearing it, and the boss is let go when nobody is left listening.
 */
public final class Briefing {
	/** Ticks before the first line, which is long enough for the players in the fight to have been counted. */
	static final int LEAD = 10;
	static final int HEAD = 40;
	static final int LINE = 40;
	private static final float BOARD_SCALE = 1.5f;
	private static final double BOARD_LIFT = 0.6;

	private final ServerLevel level;
	private final Supplier<Vec3> where;
	private final Supplier<List<ServerPlayer>> near;
	private final String id;
	private final BossFile file;
	private final Runnable hold;
	private final Runnable release;
	private final Set<UUID> skipped = new HashSet<>();
	private @Nullable Billboard board;
	private int age;
	private boolean done;

	private Briefing(ServerLevel level, Supplier<Vec3> where, Supplier<List<ServerPlayer>> near, BossFile file, Runnable hold, Runnable release) {
		this.level = level;
		this.where = where;
		this.near = near;
		this.id = file.id();
		this.file = file;
		this.hold = hold;
		this.release = release;
	}

	/** The reading for a fight, or nothing when there is no file for the boss or the setting is off. */
	public static @Nullable Briefing of(BossFight fight) {
		BossFile file = Config.get().bossFiles ? BossFiles.get(fight.fileId()) : null;
		if (file == null) {
			return null;
		}
		Mob boss = fight.boss();
		boolean[] before = new boolean[2];
		return new Briefing(fight.level(), () -> boss.position().add(0, boss.getBbHeight() + BOARD_LIFT, 0), fight::present, file, () -> {
			before[0] = boss.isNoAi();
			before[1] = boss.isInvulnerable();
			boss.setNoAi(true);
			boss.setPermanentlyInvulnerable(true);
		}, () -> {
			boss.setNoAi(before[0]);
			boss.setPermanentlyInvulnerable(before[1]);
		});
	}

	/** A reading of a boss that is not held, for creatures that are not fights of ours. */
	public static @Nullable Briefing loose(ServerLevel level, Mob boss, String id, Supplier<List<ServerPlayer>> near) {
		BossFile file = Config.get().bossFiles ? BossFiles.get(id) : null;
		return file == null ? null : new Briefing(level, () -> boss.position().add(0, boss.getBbHeight() + BOARD_LIFT, 0), near, file, () -> { }, () -> { });
	}

	/** Reads a file out beside a boss that is not one of our fights, on its own clock and without holding it still. */
	public static void readLoose(ServerLevel level, Mob boss, String id, Supplier<List<ServerPlayer>> near) {
		Briefing briefing = loose(level, boss, id, near);
		if (briefing == null) {
			return;
		}
		com.civilcraft.core.Tasks.Handle[] clock = new com.civilcraft.core.Tasks.Handle[1];
		clock[0] = com.civilcraft.core.Tasks.every(1, () -> {
			if (!briefing.tick() || boss.isRemoved()) {
				briefing.finish();
				clock[0].cancel();
			}
		});
	}

	/** Total length in ticks. */
	static int length(BossFile file) {
		return LEAD + HEAD + file.lines().size() * LINE;
	}

	/** Runs once a tick while the fight holds. True while the boss is still held. */
	public boolean tick() {
		if (done) {
			return false;
		}
		if (age == 0) {
			hold.run();
		}
		age++;
		for (ServerPlayer player : near.get()) {
			if (player.isShiftKeyDown()) {
				skipped.add(player.getUUID());
			}
		}
		if (age >= LEAD && listening().isEmpty() || age > length(file)) {
			finish();
			return false;
		}
		if (age == LEAD) {
			begin();
		} else if (age >= LEAD + HEAD && (age - LEAD - HEAD) % LINE == 0) {
			show((age - LEAD - HEAD) / LINE);
		}
		return true;
	}

	/** Ends the reading early, such as when the fight is over. */
	public void finish() {
		if (done) {
			return;
		}
		done = true;
		if (board != null) {
			board.stop();
			board = null;
		}
		release.run();
	}

	private List<ServerPlayer> listening() {
		List<ServerPlayer> out = new ArrayList<>();
		for (ServerPlayer player : near.get()) {
			if (!skipped.contains(player.getUUID())) {
				out.add(player);
			}
		}
		return out;
	}

	private void begin() {
		for (ServerPlayer player : near.get()) {
			if (BossPrefs.exempt(BossPrefs.of(player), id)) {
				skipped.add(player.getUUID());
			}
		}
		List<ServerPlayer> readers = listening();
		if (readers.isEmpty()) {
			finish();
			return;
		}
		Sfx.play(level, where.get(), SoundEvents.BEACON_ACTIVATE, 1.4f, 1.3f);
		for (ServerPlayer player : readers) {
			BossPrefs.seen(player, id);
			Txt.send(player, header(file));
			Txt.actionBar(player, "&8Sneak to skip");
		}
		board = Billboard.create(level, where.get(), 0, List.of(Txt.of("&6" + file.folk()), Txt.of("&7" + file.record()))).facesViewer(true).scale(BOARD_SCALE);
	}

	private void show(int index) {
		if (index >= file.lines().size()) {
			return;
		}
		BossFile.Line line = file.lines().get(index);
		Sfx.play(level, where.get(), SoundEvents.AMETHYST_BLOCK_CHIME, 1.6f, 0.8f + 0.1f * index);
		for (ServerPlayer player : listening()) {
			Txt.send(player, entry(line));
		}
		if (board != null) {
			board.setLines(List.of(Txt.of("&6" + file.folk()), Txt.of("&e" + line.name()), Txt.of("&7Warns: &f" + line.warns()), Txt.of("&7Answer: &a" + line.answer())));
		}
	}

	static String header(BossFile file) {
		return "&6" + file.folk() + " &8| &7" + file.record();
	}

	static String entry(BossFile.Line line) {
		return "&e" + line.name() + "\n&7Warns: &f" + line.warns() + "\n&7Answer: &a" + line.answer();
	}

	/** Sends the whole file to one player, for the bestiary and /boss. */
	public static void send(ServerPlayer player, BossFile file) {
		Txt.send(player, header(file));
		for (BossFile.Line line : file.lines()) {
			player.sendSystemMessage(Component.empty().append(Txt.of(entry(line))));
		}
	}
}
