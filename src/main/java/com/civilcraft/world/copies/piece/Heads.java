package com.civilcraft.world.copies.piece;

import com.civilcraft.core.Tasks;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Archers;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import it.unimi.dsi.fastutil.longs.Long2ByteOpenHashMap;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Turns the heads of the clay archers to the nearest person. Nothing in the world ever changes and nothing is saved.
 *
 * <p>The few dozen heads nearest to somebody are displays that turn smoothly and look them in the eye, and the block each one stands for is
 * hidden from whoever is near it. Every other head within {@link #FAR} blocks stays the block it is, and a client is only told that the
 * block looks another of its sixteen ways when that has changed. So what is paid for is the heads round people who are moving and not the
 * twenty thousand. With nobody in the world nothing runs. Bedrock is told nothing, because it is shown plain terracotta.
 */
public final class Heads {
	/** How far from a person a head is told to turn, and how far off it still turns by itself. */
	public static final int FAR = 128;
	public static final int NEAR = 26;
	/** Heads that are displays: for one person and in the whole world. */
	public static final int PER_PERSON = 36;
	public static final int PER_WORLD = 144;
	/** Heads one client may be told about in a tick, and in a tick when all of them turn at once. */
	public static final int PER_TICK = 24;
	public static final int PER_BUSY_TICK = 60;
	/** The army takes this long to notice somebody who has just stepped out, which is about as long as their screen takes. */
	private static final int HOLD = 60;
	/** Then it goes down the ranks, so many blocks a tick. */
	private static final double WAVE = 3;
	/** Somebody this near a turning display no longer sees the block behind it. */
	private static final int HIDE = 32;
	private static final int BEAT = 5;
	private static final double FASTEST = 30, HIGHEST = 24;
	private static final byte HIDDEN = -1;

	private static final Map<ServerLevel, Heads> OF = new HashMap<>();

	private final ServerLevel level;
	private final Map<Long, Live> live = new HashMap<>();
	private final Map<UUID, View> views = new HashMap<>();
	/** Heads somebody else is showing for now. */
	private final Set<Long> taken = new HashSet<>();
	private List<? extends ClayArmy.Kneeling> armies = List.of();
	private List<ServerPlayer> people = List.of();
	private long awakeUntil;
	/** Where every head looks instead of at people, and from when until when. */
	private @Nullable Vec3 far;
	private long farFrom;
	private long farUntil;
	private long leaningUntil;

	private Heads(ServerLevel level) {
		this.level = level;
	}

	/** Winds the clock, once. While nobody is with an army it costs a look at an empty map a tick. */
	public static void hook() {
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			if (OF.isEmpty()) {
				return;
			}
			for (Heads heads : List.copyOf(OF.values())) {
				if (heads.level.getGameTime() > heads.awakeUntil) {
					OF.remove(heads.level);
					heads.live.values().forEach(each -> each.scene.stop());
				} else {
					heads.tick();
				}
			}
		});
	}

	/** Keeps the heads of a world turning a while longer. Called once a second for each person in it, so they stop when the last one leaves. */
	public static Heads wake(ServerLevel level, List<? extends ClayArmy.Kneeling> armies) {
		Heads heads = OF.computeIfAbsent(level, Heads::new);
		heads.armies = armies;
		heads.awakeUntil = level.getGameTime() + 45;
		return heads;
	}

	/** The heads of a world somebody is in, or null. */
	public static @Nullable Heads of(ServerLevel level) {
		return OF.get(level);
	}

	private void tick() {
		long now = level.getGameTime();
		for (ServerPlayer player : level.players()) {
			View view = views.get(player.getUUID());
			if (view == null || view.player != player) {
				views.put(player.getUUID(), new View(player, now));
			}
		}
		people = level.players().stream().filter(player -> !player.isSpectator() && now - views.get(player.getUUID()).since >= HOLD).toList();
		if (now % BEAT == 0) {
			near(now);
		}
		for (ServerPlayer player : level.players()) {
			if (!Viewers.bedrock(player)) {
				views.get(player.getUUID()).step(now);
			}
		}
		if (now % 40 == 0) {
			views.values().removeIf(view -> view.player.hasDisconnected() || view.player.level() != level);
		}
	}

	/** Every head that can be seen looks at one far place for a while and then back at people. */
	public void lookAt(Vec3 place, int ticks) {
		far = place;
		farFrom = level.getGameTime();
		farUntil = farFrom + ticks;
	}

	/** Hides these heads from everybody until they are given back, for somebody who shows them moving. */
	public void take(Collection<BlockPos> heads) {
		heads.forEach(head -> taken.add(head.asLong()));
		heads.forEach(head -> views.values().forEach(view -> view.tell(head.asLong())));
	}

	public void giveBack(Collection<BlockPos> heads) {
		heads.forEach(head -> taken.remove(head.asLong()));
		heads.forEach(head -> views.values().forEach(view -> view.tell(head.asLong())));
	}

	/** How many heads are displays now. */
	public int turning() {
		return live.size();
	}

	/** Whoever is nearest to a place, or null when the army has not noticed anybody yet. */
	public @Nullable ServerPlayer nearest(double x, double z) {
		ServerPlayer best = null;
		double least = Double.MAX_VALUE;
		for (ServerPlayer person : people) {
			double dx = person.getX() - x, dz = person.getZ() - z, d = dx * dx + dz * dz;
			if (d < least) {
				least = d;
				best = person;
			}
		}
		return best;
	}

	private boolean elsewhere() {
		return far != null && level.getGameTime() < farUntil;
	}

	/** The way a head should look that is not a display: at the far place, at the nearest person, or as it was made. */
	private int wanted(BlockPos head, int made) {
		double x = head.getX() + 0.5, z = head.getZ() + 0.5;
		if (elsewhere()) {
			return Archers.way(x, z, far.x, far.z);
		}
		ServerPlayer person = nearest(x, z);
		return person == null ? made : Archers.way(x, z, person.getX(), person.getZ());
	}

	private @Nullable LevelChunk chunk(BlockPos at) {
		// Never loads one.
		return level.getChunkSource().getChunkNow(at.getX() >> 4, at.getZ() >> 4);
	}

	// the ones close by

	private final class Live {
		final BlockPos head;
		final Scene scene;
		final BlockDisplayElement element;
		double turn;
		double up;

		Live(BlockPos head, double turn) {
			this.head = head;
			this.turn = turn;
			scene = Scene.at(level, Vec3.atBottomCenterOf(head)).budget(SceneVfx.Kind.COSMETIC, 1).javaOnly();
			element = scene.add(Displays.viewRange(Displays.block(Archers.head(0), xf()), 1));
			scene.start();
		}

		private Xf xf() {
			return Xf.at(0, 0.1, 0).rotY((float) -turn).rotZ((float) -up).pivot(0.5f, 0.1f, 0.5f);
		}

		void follow() {
			double x = head.getX() + 0.5, y = head.getY() + 0.5, z = head.getZ() + 0.5, tx, ty, tz;
			ServerPlayer person = nearest(x, z);
			if (elsewhere()) {
				tx = far.x;
				ty = far.y;
				tz = far.z;
			} else if (person != null) {
				tx = person.getX();
				ty = person.getEyeY();
				tz = person.getZ();
			} else {
				return;
			}
			double to = Mth.wrapDegrees(Archers.degrees(x, z, tx, tz) - turn), pitch = Math.toDegrees(Math.atan2(ty - y, Math.max(1, Math.hypot(tx - x, tz - z))));
			double lift = Math.clamp(pitch, -HIGHEST, HIGHEST) - up;
			if (Math.abs(to) < 1.5 && Math.abs(lift) < 1.5) {
				return;
			}
			turn += Math.clamp(to, -FASTEST, FASTEST);
			up += Math.clamp(lift, -10, 10);
			scene.tween(element, xf(), BEAT);
		}
	}

	private void near(long now) {
		Map<Long, Double> wanted = new HashMap<>();
		if (now >= leaningUntil) {
			for (ServerPlayer person : people) {
				List<BlockPos> round = new ArrayList<>();
				for (ClayArmy.Kneeling army : armies) {
					army.heads(person.getBlockX(), person.getBlockZ(), NEAR, head -> {
						if (head.distToCenterSqr(person.getEyePosition()) <= NEAR * NEAR && !taken.contains(head.asLong()) && !army.stillAt(head.getX(), head.getZ())) {
							round.add(head.immutable());
						}
					});
				}
				round.sort(Comparator.comparingDouble(head -> head.distToCenterSqr(person.getEyePosition())));
				for (BlockPos head : round.subList(0, Math.min(PER_PERSON, round.size()))) {
					wanted.merge(head.asLong(), head.distToCenterSqr(person.getEyePosition()), Math::min);
				}
			}
		}
		List<Long> keep = wanted.entrySet().stream().sorted(Map.Entry.comparingByValue()).limit(PER_WORLD).map(Map.Entry::getKey).toList();
		Set<Long> kept = new HashSet<>(keep);
		for (Iterator<Map.Entry<Long, Live>> it = live.entrySet().iterator(); it.hasNext(); ) {
			Map.Entry<Long, Live> entry = it.next();
			Live each = entry.getValue();
			if (each.scene.isEnded() || !Archers.isHead(level.getBlockState(each.head))) {
				each.scene.stop();
				it.remove();
			} else if (!kept.contains(entry.getKey())) {
				// The block is back before the display goes, so nobody is without a head in between.
				it.remove();
				views.values().forEach(view -> view.tell(entry.getKey()));
				Tasks.later(taken.contains(entry.getKey()) ? 1 : 4, each.scene::stop);
			}
		}
		for (long key : keep) {
			if (live.containsKey(key)) {
				continue;
			}
			BlockPos head = BlockPos.of(key);
			LevelChunk chunk = chunk(head);
			if (chunk == null || !Archers.isHead(chunk.getBlockState(head)) || buried(head)) {
				continue;
			}
			ServerPlayer person = nearest(head.getX() + 0.5, head.getZ() + 0.5);
			View view = person == null ? null : views.get(person.getUUID());
			int seen = view == null ? HIDDEN : view.told.getOrDefault(key, HIDDEN);
			Live made = new Live(head, (seen == HIDDEN ? Archers.turn(chunk.getBlockState(head)) : seen) * 360.0 / Archers.WAYS);
			if (made.scene.isSkipped() || made.scene.isEnded()) {
				made.scene.stop();
				continue;
			}
			live.put(key, made);
			// The display is there first and the block goes after it, for the same reason.
			Tasks.later(2, () -> views.values().forEach(each -> each.tell(key)));
		}
		live.values().forEach(Live::follow);
	}

	/** Whether a head is still in the earth, where nobody sees it and there is no room to turn. */
	private boolean buried(BlockPos head) {
		for (Direction side : Direction.Plane.HORIZONTAL) {
			BlockPos next = head.relative(side);
			LevelChunk there = chunk(next);
			if (there == null || !there.getBlockState(next).canOcclude()) {
				return false;
			}
		}
		return true;
	}

	// the rest

	/** What one client has been told about the heads round it. */
	private final class View {
		final ServerPlayer player;
		final long since;
		final Long2ByteOpenHashMap told = new Long2ByteOpenHashMap();
		private long[] round = {};
		private int cursor;
		private int atX = Integer.MIN_VALUE;
		private int atZ;
		private long counted;
		private long loud;
		private int turned;

		View(ServerPlayer player, long now) {
			this.player = player;
			this.since = now;
		}

		void step(long now) {
			long here = now - since - HOLD;
			if (here < 0) {
				return;
			}
			if (here == 0) {
				uproar();
			}
			if (Math.abs(player.getX() - atX) > 8 || Math.abs(player.getZ() - atZ) > 8) {
				list();
			}
			if (round.length == 0) {
				return;
			}
			boolean first = here < 160, busy = first || far != null && (now - farFrom < 60 || Math.abs(now - farUntil) < 60);
			int budget = busy ? PER_BUSY_TICK : PER_TICK, looks = Math.min(round.length, round.length / (busy ? 8 : 20) + 1);
			for (int i = 0; i < looks && budget > 0; i++) {
				cursor = cursor + 1 >= round.length ? 0 : cursor + 1;
				if (first && BlockPos.of(round[cursor]).distToCenterSqr(player.getX(), player.getY(), player.getZ()) > Mth.square(8 + here * WAVE)) {
					// It has not come down the ranks this far yet.
					cursor = -1;
					break;
				}
				if (tell(round[cursor])) {
					budget--;
					turned++;
				}
			}
			if (now - counted >= 20) {
				grind(now);
				counted = now;
				turned = 0;
			}
		}

		/** The heads round the client, a chunk at a time from the nearest out, since the client draws a chunk again for one head as for four. */
		private void list() {
			atX = player.getBlockX();
			atZ = player.getBlockZ();
			List<BlockPos> heads = new ArrayList<>();
			for (ClayArmy.Kneeling army : armies) {
				army.heads(atX, atZ, FAR, head -> {
					if (!army.stillAt(head.getX(), head.getZ())) {
						heads.add(head.immutable());
					}
				});
			}
			heads.sort(Comparator.<BlockPos>comparingInt(head -> Mth.square((head.getX() >> 4 << 4) + 8 - atX) + Mth.square((head.getZ() >> 4 << 4) + 8 - atZ))
				.thenComparingLong(head -> ChunkPos.pack(head.getX() >> 4, head.getZ() >> 4)));
			round = heads.stream().mapToLong(BlockPos::asLong).toArray();
			cursor = -1;
			told.keySet().removeIf(key -> !player.getChunkTrackingView().contains(BlockPos.getX(key) >> 4, BlockPos.getZ(key) >> 4));
		}

		/** Tells the client which way a head looks now, if that is not what it thinks. Whether anything was sent. */
		boolean tell(long key) {
			if (Viewers.bedrock(player) || player.hasDisconnected() || player.level() != level) {
				return false;
			}
			BlockPos head = BlockPos.of(key);
			LevelChunk chunk = chunk(head);
			if (chunk == null || !player.getChunkTrackingView().contains(chunk.getPos()) || player.connection.chunkSender.isPending(chunk.getPos().pack())) {
				told.remove(key);
				return false;
			}
			BlockState state = chunk.getBlockState(head);
			if (!Archers.isHead(state)) {
				told.remove(key);
				return false;
			}
			byte made = (byte) Archers.turn(state), thinks = told.getOrDefault(key, made);
			boolean hide = taken.contains(key) || live.containsKey(key) && head.distToCenterSqr(player.getEyePosition()) < HIDE * HIDE;
			byte wants = hide ? HIDDEN : (byte) wanted(head, made);
			if (wants == thinks || thinks == made && !hide && buried(head)) {
				return false;
			}
			told.put(key, wants);
			player.connection.send(new ClientboundBlockUpdatePacket(head, hide ? Blocks.BARRIER.defaultBlockState() : Archers.head(wants)));
			return true;
		}

		private Vec3 ahead(double far) {
			return player.getEyePosition().add(player.getLookAngle().multiply(1, 0, 1).scale(far));
		}

		/** The first time, all of them: clay on clay, close by and then further and further down the ranks. */
		private void uproar() {
			for (int i = 0; i < 9; i++) {
				double gone = 3 + i * 5, volume = 1.7 - i * 0.13, pitch = 0.66 - i * 0.018;
				Tasks.later(1 + i * 5, () -> {
					if (player.level() == level && !player.hasDisconnected()) {
						Acts.sound(level, ahead(gone), "block.grindstone.use", volume, pitch);
						Acts.sound(level, ahead(gone * 0.6), "block.decorated_pot.step", volume, 0.5);
					}
				});
			}
			loud = since + HOLD + 90;
		}

		/** The sound of it afterwards, louder the more of them turned in the last second. */
		private void grind(long now) {
			if (turned >= 14 && now >= loud) {
				Acts.sound(level, ahead(6), "block.grindstone.use", Math.min(0.7, 0.12 + turned / 200.0), 0.5 + level.getRandom().nextDouble() * 0.08);
				loud = now + 45 + level.getRandom().nextInt(30);
			}
		}
	}

	// the inch

	/**
	 * The figures round a person lean towards higher x and stand up again, all together, like books on a shelf that is half empty. For the
	 * few seconds it takes they are displays and their blocks are hidden. {@code degrees} is how far.
	 */
	public void lean(ServerPlayer player, double degrees, int hold) {
		long now = level.getGameTime();
		if (now < leaningUntil) {
			return;
		}
		List<BlockPos> heads = new ArrayList<>();
		for (ClayArmy.Kneeling army : armies) {
			army.heads(player.getBlockX(), player.getBlockZ(), 30, head -> {
				if (Math.abs(head.getY() - player.getY()) < 14 && !taken.contains(head.asLong())) {
					heads.add(head.immutable());
				}
			});
		}
		heads.sort(Comparator.comparingDouble(head -> head.distToCenterSqr(player.position())));
		List<BlockPos> chosen = heads.stream().filter(head -> chunk(head) != null && Archers.isHead(level.getBlockState(head)) && Archers.is(level.getBlockState(head.below(4)))
			&& Archers.is(level.getBlockState(head.below(2)))).limit(26).toList();
		if (chosen.isEmpty()) {
			return;
		}
		leaningUntil = now + 40 + hold;
		List<ServerPlayer> watching = level.players().stream().filter(each -> !Viewers.bedrock(each) && each.distanceToSqr(player) < 48 * 48).toList();
		for (BlockPos head : chosen) {
			BlockPos foot = head.below(Archers.HEAD_LAYER);
			int quarter = Archers.quarter(level, foot);
			double yaw = quarter * 90, look = wanted(head, quarter * 4) * 360.0 / Archers.WAYS;
			Scene scene = Scene.at(level, Vec3.atBottomCenterOf(foot).add(0, 0.02, 0)).budget(SceneVfx.Kind.COSMETIC, 3).javaOnly();
			ClayMan man = new ClayMan(scene, Vec3.ZERO, 1, yaw);
			man.pose(yaw, 0, 0, look, 0, 0);
			scene.start();
			if (scene.isSkipped()) {
				scene.stop();
				continue;
			}
			List<BlockPos> rest = List.of(foot.above(), foot.above(3));
			scene.at(4, () -> {
				take(List.of(head));
				rest.forEach(part -> watching.forEach(each -> each.connection.send(new ClientboundBlockUpdatePacket(part, Blocks.BARRIER.defaultBlockState()))));
			});
			scene.at(10, () -> man.pose(yaw, degrees, 0, look, 0, 9));
			scene.at(20 + hold, () -> man.pose(yaw, 0, 0, look, 0, 9));
			scene.onEnd(() -> {
				giveBack(List.of(head));
				rest.forEach(part -> watching.stream().filter(each -> each.level() == level && !each.hasDisconnected())
					.forEach(each -> each.connection.send(new ClientboundBlockUpdatePacket(level, part))));
			});
			scene.lifetime(34 + hold);
		}
		Acts.sound(level, player.position(), "block.chiseled_bookshelf.insert", 2, 0.5);
		Tasks.later(10, () -> Acts.sound(level, player.position(), "block.grindstone.use", 1.4, 0.5));
	}
}
