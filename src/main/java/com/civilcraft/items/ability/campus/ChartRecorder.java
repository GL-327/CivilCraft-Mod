package com.civilcraft.items.ability.campus;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.items.ability.finds.Finds;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.phys.Vec3;

/** Chart Recorder: writes down where whoever carries it walks and draws the way back for them, without the circles they went round in. */
final class ChartRecorder {
	private static final int PERIOD = 10;
	private static final Map<UUID, Track> TRACKS = new HashMap<>();

	private ChartRecorder() {
	}

	/** The way somebody came: a point every few blocks, the oldest first. */
	static final class Track {
		static final double STEP = 3;
		/** Further than this between two looks and somebody was carried, so the paper starts again. */
		static final double JUMP = 28;
		static final int MOST = 700;
		/** So close to an older point and it was a circle. What lies between is left out. */
		private static final double MEETS = 2.6;
		private static final int YOUNG = 3;

		final ServerLevel level;
		final List<Vec3> points = new ArrayList<>();

		Track(ServerLevel level) {
			this.level = level;
		}

		void note(Vec3 at) {
			if (points.isEmpty()) {
				points.add(at);
				return;
			}
			double far = points.getLast().distanceTo(at);
			if (far > JUMP) {
				points.clear();
				points.add(at);
				return;
			}
			if (far < STEP) {
				return;
			}
			for (int i = 0; i < points.size() - YOUNG; i++) {
				if (points.get(i).distanceTo(at) < MEETS) {
					points.subList(i + 1, points.size()).clear();
					return;
				}
			}
			points.add(at);
			if (points.size() > MOST) {
				points.removeFirst();
			}
		}

		/** The blocks from somewhere back to where it began. */
		double back(Vec3 from) {
			double sum = points.isEmpty() ? 0 : points.getLast().distanceTo(from);
			for (int i = 1; i < points.size(); i++) {
				sum += points.get(i).distanceTo(points.get(i - 1));
			}
			return sum;
		}
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			TRACKS.clear();
			Tasks.every(PERIOD, () -> tick(server));
		});
	}

	private static void tick(MinecraftServer server) {
		for (ServerPlayer player : server.getPlayerList().getPlayers()) {
			if (player.isAlive() && !player.isSpectator() && Finds.carries(player, Campus.RECORDER)) {
				note(player);
			}
		}
		TRACKS.keySet().removeIf(id -> server.getPlayerList().getPlayer(id) == null);
	}

	static Track note(ServerPlayer player) {
		Track track = TRACKS.get(player.getUUID());
		if (track == null || track.level != player.level()) {
			track = new Track(player.level());
			TRACKS.put(player.getUUID(), track);
		}
		track.note(player.position());
		return track;
	}

	static boolean show(AbilityUse use) {
		ServerPlayer player = use.player();
		WayBack shown = Act.of(player, WayBack.class);
		if (shown != null) {
			shown.finish(false);
			City.tell(player, "&7The needle goes back to writing.");
			return true;
		}
		Track track = note(player);
		if (track.back(player.position()) < Track.STEP * 2) {
			return City.refuse(player, "There is nothing on the paper yet. Walk a little.");
		}
		new WayBack(player, track).begin();
		Sfx.playTo(player, SoundEvents.UI_CARTOGRAPHY_TABLE_TAKE_RESULT, 1f, 0.8f);
		return true;
	}

	/** Draws the paper on the ground until somebody is back where it begins. */
	private static final class WayBack extends Act {
		private static final int STAYS = 20 * 180;
		private static final int DRAWN = 5;
		/** How many points of it are drawn at once, and how fast the spark that shows the way runs along them. */
		private static final int AHEAD = 16;
		private static final int WHITE = 0xFFF6DA;
		private static final int ORANGE = 0xFF8A2A;

		private final Track track;
		private double spark;

		private WayBack(ServerPlayer owner, Track track) {
			super(owner);
			this.track = track;
		}

		@Override
		protected boolean step(int age) {
			if (TRACKS.get(owner.getUUID()) != track) {
				return false;
			}
			List<Vec3> points = track.points;
			double left = track.back(owner.position());
			if (left < Track.STEP * 1.5) {
				City.tell(owner, "&fThis is where it begins.");
				Sfx.playTo(owner, SoundEvents.NOTE_BLOCK_BELL.value(), 1f, 1.2f);
				return false;
			}
			if (age % DRAWN == 0) {
				Vec3 from = owner.position();
				for (int i = points.size() - 1; i >= 0 && i >= points.size() - AHEAD; i--) {
					line(from, points.get(i), Viewers.dust(ORANGE, 1.1f));
					from = points.get(i);
				}
			}
			spark = spark >= Math.min(AHEAD, points.size()) - 0.5 ? 0 : spark + 0.5;
			int at = points.size() - 1 - (int) spark;
			if (at >= 0) {
				Vec3 a = at + 1 < points.size() ? points.get(at + 1) : owner.position();
				Vec3 where = a.lerp(points.get(at), spark % 1);
				level.sendParticles(owner, Viewers.dust(WHITE, 2.2f), true, true, where.x, where.y + 0.35, where.z, 3, 0.05, 0.05, 0.05, 0);
			}
			if (age % 20 == 0) {
				City.tell(owner, "&f" + Txt.num(Math.round(left)) + " &7blocks back to where it begins");
			}
			return age < STAYS;
		}

		private void line(Vec3 from, Vec3 to, ParticleOptions dust) {
			int steps = Math.clamp((int) Math.ceil(from.distanceTo(to) / 0.75), 1, 40);
			for (int i = 1; i <= steps; i++) {
				Vec3 at = from.lerp(to, i / (double) steps);
				level.sendParticles(owner, dust, true, true, at.x, at.y + 0.2, at.z, 1, 0, 0, 0, 0);
			}
		}

		@Override
		protected void end(boolean cut) {
		}
	}
}
