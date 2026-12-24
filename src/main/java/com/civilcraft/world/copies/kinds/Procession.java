package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.piece.CrossingLand;
import com.civilcraft.world.copies.piece.CrossingRoad;
import com.civilcraft.world.copies.piece.Elephant;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.WeakHashMap;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The column of E12: thirty seven painted elephants two abreast, half a mile of them, going up the road without stopping. They come out of a line
 * on the ice, and before the last turning place they go into a line again, so none of them has ever got to the top.
 *
 * <p>Nothing of them is in the world. Where each one is follows from how far the first has walked, so it costs a few sums a tick, and with nobody
 * in the copy it costs nothing. {@link ProcessionSight} draws them for somebody on Java, {@link ProcessionBlocks} lays them in blocks for somebody
 * on Bedrock and {@link Howdah} carries whoever is in one of the castles.
 */
public final class Procession {
	public static final int COUNT = 37;
	/** From one to the next along the road, and how far each walks from the middle of it: the even ones on the right. */
	public static final double APART = 21.75, LANE = 3.6;
	/** Blocks in a tick. Somebody on foot is a little faster. */
	public static final double SPEED = 0.15;
	/** Where they come out of nothing and where they go into it, along the road, and over how many blocks. */
	public static final double IN = -424, OUT = CrossingRoad.rampTo(4) - 40, THINS = 34;
	/** Where they go into it on the days when nobody stands in their way: over the saddle, at the gate of the inn. */
	public static final double TOP = CrossingRoad.LONG + 66;
	/** Where the first one is when somebody comes to a copy that has been empty. The last of them is out on the ice then. */
	static final double FIRST = 470;
	private static final int EMPTY = 20 * 60;

	private static final Map<ServerLevel, Procession> OF = new HashMap<>();
	/** How far the first had walked when a copy was left, and when that was. */
	private static final Map<ServerLevel, double[]> LEFT = new WeakHashMap<>();

	/** One of them at a moment: how far along the road, where the ground under his middle is, how he stands, how far he has walked in strides and how much of him there is. */
	record Place(double s, Vec3 at, double heading, double slope, double steps, double whole) {
		Vec3 on(double a, double h, double b) {
			return at.add(Elephant.place(heading, slope, a, h, b));
		}

		Vec3 from(Vec3 world) {
			return Elephant.on(heading, slope, world.subtract(at));
		}
	}

	final ServerLevel level;
	final CrossingLand land;
	private final Map<UUID, ProcessionSight> sights = new HashMap<>();
	private final Map<UUID, ProcessionBlocks> plain = new HashMap<>();
	final Howdah howdah;
	private final Place[] now = new Place[COUNT];
	private final int[] footfalls = new int[COUNT];
	private double walked, pace = 1, loop = OUT - IN;
	private long awakeUntil, stopUntil, sideFrom = -1000, openUntil;

	private Procession(ServerLevel level, CrossingLand land) {
		this.level = level;
		this.land = land;
		this.howdah = new Howdah(this);
		double[] left = LEFT.remove(level);
		this.walked = left != null && level.getGameTime() - left[1] < EMPTY ? left[0] : FIRST - IN;
		places();
	}

	static void hook() {
		ServerTickEvents.START_SERVER_TICK.register(server -> OF.values().forEach(each -> each.howdah.before()));
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			for (Procession each : List.copyOf(OF.values())) {
				if (each.level.getGameTime() > each.awakeUntil) {
					OF.remove(each.level);
					LEFT.put(each.level, new double[] {each.walked, each.level.getGameTime()});
					each.close();
				} else {
					each.tick();
				}
			}
		});
		ServerPlayConnectionEvents.DISCONNECT.register((handler, server) -> OF.values().forEach(each -> each.howdah.gone(handler.player)));
	}

	/** When a server has stopped its worlds are gone, and so is what walked in them. */
	static void forget() {
		OF.clear();
		LEFT.clear();
	}

	/** Keeps the column of a world walking a while longer. Called once a second for each person in it. */
	static Procession wake(ServerLevel level, CrossingLand land) {
		Procession column = OF.get(level);
		if (column == null || column.land != land) {
			if (column != null) {
				column.close();
			}
			column = new Procession(level, land);
			OF.put(level, column);
		}
		column.awakeUntil = level.getGameTime() + 45;
		return column;
	}

	public static @Nullable Procession of(ServerLevel level) {
		return OF.get(level);
	}

	private void close() {
		howdah.close();
		sights.values().forEach(ProcessionSight::close);
		plain.values().forEach(ProcessionBlocks::close);
	}

	// where they are

	/** Where one of them is so many ticks from now, if nothing stops him. */
	Place at(int i, double ahead) {
		double along = walked + ahead * SPEED * pace - i * APART, s = IN + along - loop * Math.floor(along / loop), lane = i % 2 == 0 ? LANE : -LANE;
		Vec3 ground = CrossingRoad.at(s, lane);
		double slope = Math.atan2(CrossingRoad.high(s + 8) - CrossingRoad.high(s - 8), 16);
		double whole = Math.clamp(Math.min(s - IN, out(s) - s) / THINS, 0, 1);
		return new Place(s, new Vec3(land.x + ground.x, ground.y, land.z + ground.z), CrossingRoad.heading(s), slope, s / Elephant.STRIDE + i * 0.37, whole);
	}

	Place now(int i) {
		return now[i];
	}

	/** Where one of them who is so far along the road goes into a line. Whoever is past the last turn when the way is shut again may still go on. */
	double out(double s) {
		return level.getGameTime() < openUntil || s > OUT + 1 && loop > OUT - IN ? TOP : OUT;
	}

	/**
	 * The one who held them all up is gone. For so many ticks they walk on, through the last turn and over the top, and with nobody in a castle
	 * the first of them is right behind him.
	 */
	void open(int ticks) {
		openUntil = level.getGameTime() + ticks;
		boolean ridden = level.players().stream().anyMatch(howdah::rides);
		walked = (ridden ? now[0].s : Math.max(now[0].s, OUT - 90)) - IN;
		loop = TOP - IN;
		places();
		sights.values().forEach(ProcessionSight::again);
	}

	boolean open() {
		return level.getGameTime() < openUntil;
	}

	/** How often one of them has come round. */
	int round(int i) {
		return (int) Math.floor((walked - i * APART) / loop);
	}

	private void places() {
		for (int i = 0; i < COUNT; i++) {
			now[i] = at(i, 0);
		}
	}

	/** Which of them is nearest to a place on the ground, and how far off his middle is. */
	int nearest(Vec3 to) {
		int best = 0;
		double least = Double.MAX_VALUE;
		for (int i = 0; i < COUNT; i++) {
			double d = now[i].at.distanceToSqr(to);
			if (d < least) {
				least = d;
				best = i;
			}
		}
		return best;
	}

	/** Moves the whole column so that the first of them is at a place along the road. For tests and for looking at it. */
	public void set(double s) {
		walked = s - IN;
		places();
		sights.values().forEach(ProcessionSight::again);
	}

	public double first() {
		return now[0].s;
	}

	// small wrong things

	/** All of them stop where they are for a while. */
	void stop(int ticks) {
		stopUntil = level.getGameTime() + ticks;
	}

	boolean stopped() {
		return pace < 0.05;
	}

	/** All of them turn so that whoever looks sees the edge of the board, stay so for a second and turn back. */
	void sideOn() {
		sideFrom = level.getGameTime();
	}

	/** How far they are turned from the way they should stand, from 0 to 1, so many ticks from now. */
	double edge(double ahead) {
		double t = level.getGameTime() + ahead - sideFrom;
		return t < 0 || t > 44 ? 0 : t < 9 ? t / 9 : t < 35 ? 1 : (44 - t) / 9;
	}

	// every tick

	private void tick() {
		long time = level.getGameTime();
		pace += Math.clamp((time < stopUntil ? 0 : 1) - pace, -0.05, 0.03);
		walked += SPEED * pace;
		places();
		List<ServerPlayer> people = level.players();
		sights.values().removeIf(sight -> {
			boolean gone = sight.viewer.level() != level || sight.viewer.hasDisconnected() || !people.contains(sight.viewer) || Viewers.bedrock(sight.viewer);
			if (gone) {
				sight.close();
			}
			return gone;
		});
		plain.values().removeIf(sight -> {
			boolean gone = sight.viewer.level() != level || sight.viewer.hasDisconnected() || !people.contains(sight.viewer) || !Viewers.bedrock(sight.viewer);
			if (gone) {
				sight.close();
			}
			return gone;
		});
		howdah.tick(people);
		for (ServerPlayer player : people) {
			if (Viewers.bedrock(player)) {
				plain.computeIfAbsent(player.getUUID(), id -> new ProcessionBlocks(player, this)).tick(time);
			} else {
				sights.computeIfAbsent(player.getUUID(), id -> new ProcessionSight(player, this)).tick(time);
			}
			if (time % 2 == 0) {
				shove(player);
			}
			Crossing.cold(player, land, howdah.rides(player), time);
		}
		footfalls(people, time);
	}

	/** Each foot that comes down near somebody is heard, and the snow jumps. The bells on them and the pins in their joints are heard as well. */
	private void footfalls(List<ServerPlayer> people, long time) {
		if (people.isEmpty()) {
			return;
		}
		for (int i = 0; i < COUNT; i++) {
			Place p = now[i];
			int beats = (int) Math.floor(p.steps * 4);
			if (beats == footfalls[i]) {
				continue;
			}
			footfalls[i] = beats;
			double near = Double.MAX_VALUE;
			for (ServerPlayer player : people) {
				near = Math.min(near, player.position().distanceToSqr(p.at));
			}
			if (near > 56 * 56 || p.whole < 0.5 || stopped()) {
				continue;
			}
			// A quarter of a stride after the one before each of the four comes down in turn.
			double[] foot = Elephant.feet(p.steps)[Math.floorMod(-beats, 4)];
			Vec3 at = p.on(foot[0], 0.1, foot[1]);
			double loud = near < 24 * 24 ? 1.6 : 0.9;
			Acts.sound(level, at, "entity.ravager.step", loud, 0.5);
			Acts.sound(level, at, "block.snow.break", loud * 0.8, 0.5);
			level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), at.x, at.y + 0.2, at.z, 14, 1.6, 0.15, 0.8, 0.08);
			if ((beats + i) % 3 == 0) {
				Acts.sound(level, p.on(0, 24, 0), "block.note_block.bell", 0.35, 0.9 + (i * 7 % 10) * 0.05);
			}
			if ((beats + i * 3) % 7 == 0) {
				Acts.sound(level, p.on(8, 20, 0), "entity.creaking.sway", 0.8, 0.6);
			}
		}
	}

	/** Somebody who stands where a leg goes by is pushed aside. He has not seen them. */
	private void shove(ServerPlayer player) {
		if (player.isSpectator() || player.isPassenger() || player.getAbilities().flying || !player.isAlive()) {
			return;
		}
		for (int i = 0; i < COUNT; i++) {
			Place p = now[i];
			if (p.whole < 0.6 || p.at.distanceToSqr(player.position()) > 30 * 30) {
				continue;
			}
			Vec3 on = p.from(player.position());
			if (on.y < -2 || on.y > 13 || Math.abs(on.z) > Elephant.LEGS + 0.5) {
				continue;
			}
			for (double[] foot : Elephant.feet(p.steps)) {
				if (Math.abs(on.x - foot[0]) < 5.2 && Math.abs(on.z - foot[1]) < 1.6 && on.y < 9) {
					double side = on.z == 0 ? 1 : Math.signum(on.z);
					Vec3 way = new Vec3(-Math.sin(p.heading) * side, 0, Math.cos(p.heading) * side).add(Math.cos(p.heading) * 0.3, 0, Math.sin(p.heading) * 0.3);
					player.setDeltaMovement(way.scale(0.42).add(0, 0.12, 0));
					player.connection.send(new ClientboundSetEntityMotionPacket(player));
					if (Acts.every(player, "crossing_shove", 4)) {
						Acts.sound(level, player.position(), "block.wood.hit", 1.2, 0.5);
						Txt.actionBar(player, "&7A leg goes by. &fHe has not seen you.");
					}
					return;
				}
			}
		}
	}
}
