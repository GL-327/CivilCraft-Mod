package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.Tester;
import com.civilcraft.stats.Mana;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.world.copies.Archers;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.piece.ClayArmy;
import com.civilcraft.world.copies.piece.Heads;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.RecordComponent;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ParticleStatus;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.Container;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.ChatVisiblity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * What only the clay army does, on a running server and without a client: its heads follow whoever is there, its books and boxes fill, a figure
 * that is hit goes to pieces and the ones beside it get up, and at dusk all of them look at the far end. Runs only when {@code CC_ARMY} is set.
 */
public class ArmyOnServerTest {
	private static final String TAG = "[army] ";
	private static final int VIEW = 7;

	private record Step(String what, int then, Runnable act) {
	}

	private final Deque<Step> steps = new ArrayDeque<>();
	private final List<String> bugs = new ArrayList<>();
	private final Set<Long> forced = new HashSet<>();
	/** Which way each head looks as far as the one client knows, or -1 where a display took its place. */
	private final Map<BlockPos, Integer> told = new HashMap<>();
	private int pause;
	private int packets;
	private int before;
	private Copy copy;
	private ServerLevel level;
	private CopySites sites;
	private Ranks.Loess land;
	private ServerPlayer player;
	private EmbeddedChannel channel;
	private BlockPos broken;
	private long began;

	private static void log(String line) {
		System.out.println(TAG + line);
	}

	private void bug(String line) {
		bugs.add(line);
		log("BUG " + line);
	}

	private void next(String what, int then, Runnable act) {
		steps.add(new Step(what, then, act));
	}

	private void check(boolean good, String line) {
		if (good) {
			log(line);
		} else {
			bug(line);
		}
	}

	@GameTest(maxTicks = 20000)
	public void theArmyMindsWhoeverIsThere(GameTestHelper helper) {
		String asked = System.getenv("CC_ARMY");
		if (asked == null || asked.isBlank()) {
			helper.succeed();
			return;
		}
		copy = Copies.byLabel("E11");
		MinecraftServer server = helper.getLevel().getServer();
		next("opening", 1, () -> {
			level = CopyWorlds.level(copy);
			sites = CopyWorlds.sites(copy);
			land = (Ranks.Loess) hidden("land");
			before = server.getPlayerList().getViewDistance();
			join(server);
		});
		next("in front of the ranks", 320, () -> go(sites.subject()));
		next("who looks", 1, () -> looks("the first ranks", null));
		next("walking along the ranks", 200, () -> go(near(land.pit.at(ClayArmy.SUBJECT + 26, ClayArmy.MIDDLE, 1), 8)));
		next("who still looks", 1, () -> looks("the ranks further on", null));
		next("the bookend", 1, this::bookend);
		next("to the far end", 60, () -> go(near(farEnd().offset(0, 0, 12), 12)));
		next("the other bookend", 1, this::otherBookend);
		next("the corners", 1, this::corners);
		next("back to the ranks", 40, () -> go(sites.subject()));
		next("hitting one that turns", 80, () -> hit(false));
		next("who got up", 60, this::gotUp);
		next("after them", 1, () -> check(risen().isEmpty(), risen().size() + " of them are left after they were beaten"));
		next("hitting one that never turned", 4, () -> hit(true));
		next("what was in it", 60, this::inside);
		next("leaning", 80, () -> {
			go(sites.subject());
			Heads.of(level).lean(player, 5, 14);
		});
		next("the felt", 170, () -> call("slide", player, level));
		next("dusk", 90, () -> {
			go(sites.subject());
			time(server, 12600);
		});
		next("who looks at dusk", 170, () -> looks("the ranks at dusk", new Vec3(land.x + 0.5, Ranks.BASE + 4, land.pit.south - ClayArmy.LENGTH - 60)));
		next("who looks after dusk", 1, () -> looks("the ranks after dusk", null));
		next("evening", 100, () -> time(server, 11500));
		next("the deepest pit", 140, () -> go(near(sites.pieceZone("level"), 8)));
		next("who looks down there", 1, () -> looks("the deepest pit", null));
		next("the hole in it", 100, () -> go(near(sites.pieceZone("thin"), 8)));
		next("morning", 1, () -> time(server, 1000));

		helper.onEachTick(() -> {
			listen();
			if (pause-- > 0) {
				return;
			}
			while (!steps.isEmpty()) {
				Step step = steps.poll();
				log("-- " + step.what + ", " + (System.nanoTime() - began) / 1_000_000 + " ms since the last");
				began = System.nanoTime();
				try {
					step.act.run();
				} catch (RuntimeException | Error thrown) {
					bug(step.what + " threw " + thrown);
					thrown.printStackTrace();
				}
				if (step.then > 0) {
					pause = step.then;
					return;
				}
			}
			if (player != null) {
				server.getPlayerList().remove(player);
				server.getPlayerList().setViewDistance(before);
				player = null;
				for (long chunk : forced) {
					level.setChunkForced(ChunkPos.unpack(chunk).x(), ChunkPos.unpack(chunk).z(), false);
				}
				log(bugs.isEmpty() ? "nothing is wrong with the army" : bugs.size() + " things are wrong with the army");
			}
			helper.assertTrue(bugs.isEmpty(), bugs.size() + " things are wrong with the army, the first: " + (bugs.isEmpty() ? "" : bugs.getFirst()));
			helper.succeed();
		});
	}

	// somebody who is there

	private void join(MinecraftServer server) {
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "army-visitor"), false);
		player = new ServerPlayer(server, server.overworld(), cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		channel = new EmbeddedChannel(connection);
		server.getPlayerList().placeNewPlayer(connection, player, cookie);
		player.setGameMode(GameType.SURVIVAL);
		// The test server sends next to nothing unless it is asked for more.
		server.getPlayerList().setViewDistance(VIEW);
		player.updateOptions(new ClientInformation("en_us", VIEW, ChatVisiblity.FULL, true, 0, HumanoidArm.RIGHT, false, false, ParticleStatus.ALL));
		Tester.set(player.getUUID(), true);
		player.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.RESISTANCE, -1, 4));
	}

	/** Takes what the server sent, the way a client would. */
	private void listen() {
		if (player == null) {
			return;
		}
		player.connection.chunkSender.onChunkBatchReceivedByClient(64);
		for (Object message; (message = channel.outboundMessages().poll()) != null; ) {
			packets++;
			if (message instanceof ClientboundBlockUpdatePacket update) {
				if (Archers.isHead(update.getBlockState())) {
					told.put(update.getPos().immutable(), Archers.turn(update.getBlockState()));
				} else if (update.getBlockState().is(Blocks.BARRIER)) {
					told.put(update.getPos().immutable(), -1);
				} else {
					told.remove(update.getPos());
				}
			}
		}
	}

	private void go(BlockPos at) {
		for (int cx = at.getX() - 72 >> 4; cx <= at.getX() + 72 >> 4; cx++) {
			for (int cz = at.getZ() - 72 >> 4; cz <= at.getZ() + 72 >> 4; cz++) {
				level.getChunk(cx, cz);
				if (forced.add(ChunkPos.pack(cx, cz))) {
					level.setChunkForced(cx, cz, true);
				}
			}
		}
		player.teleportTo(level, at.getX() + 0.5, at.getY(), at.getZ() + 0.5, Set.of(), 180, 0, true);
		Damage.heal(player, 1e9);
		Mana.restore(player, 1e9);
	}

	private static boolean free(BlockState state) {
		return state.getCollisionShape(net.minecraft.world.level.EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty() || state.is(net.minecraft.tags.BlockTags.WOOL_CARPETS);
	}

	/** The nearest spot to a place where somebody can stand. */
	private BlockPos near(BlockPos at, int reach) {
		level.getChunk(at);
		return BlockPos.betweenClosedStream(at.offset(-reach, -3, -reach), at.offset(reach, 3, reach)).map(BlockPos::immutable)
			.filter(each -> free(level.getBlockState(each)) && free(level.getBlockState(each.above())) && level.getBlockState(each.below()).isFaceSturdy(level, each.below(), Direction.UP))
			.min(Comparator.comparingDouble(each -> each.distSqr(at))).orElseThrow(() -> new IllegalStateException("nobody can stand within " + reach + " of " + at.toShortString()));
	}

	private static void time(MinecraftServer server, int hour) {
		server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), "time set " + hour);
	}

	// what is not for everybody

	private static Object hidden(String name) {
		try {
			Field field = Ranks.class.getDeclaredField(name);
			field.setAccessible(true);
			return field.get(null);
		} catch (ReflectiveOperationException error) {
			throw new IllegalStateException(error);
		}
	}

	private static Object call(String name, Object... with) {
		Method method = Arrays.stream(Ranks.class.getDeclaredMethods()).filter(each -> each.getName().equals(name) && each.getParameterCount() == with.length).findFirst().orElseThrow();
		try {
			method.setAccessible(true);
			return method.invoke(null, with);
		} catch (ReflectiveOperationException error) {
			throw new IllegalStateException(name + " failed", error.getCause() == null ? error : error.getCause());
		}
	}

	private static Object part(Object of, String name) {
		try {
			RecordComponent found = Arrays.stream(of.getClass().getRecordComponents()).filter(each -> each.getName().equals(name)).findFirst().orElseThrow();
			found.getAccessor().setAccessible(true);
			return found.getAccessor().invoke(of);
		} catch (ReflectiveOperationException error) {
			throw new IllegalStateException(error);
		}
	}

	// the heads

	@SuppressWarnings("unchecked")
	private static List<ClayArmy.Kneeling> armies() {
		return (List<ClayArmy.Kneeling>) hidden("armies");
	}

	private static boolean still(BlockPos head) {
		return armies().stream().anyMatch(army -> army.stillAt(head.getX(), head.getZ()));
	}

	private List<BlockPos> heads(int reach) {
		List<BlockPos> all = new ArrayList<>();
		armies().forEach(army -> army.heads(player.getBlockX(), player.getBlockZ(), reach, head -> all.add(head.immutable())));
		all.removeIf(head -> !Archers.isHead(level.getBlockState(head)));
		all.sort(Comparator.comparingDouble(head -> head.distToCenterSqr(player.position())));
		return all;
	}

	/** Counts who looks at the visitor, or at a far place. */
	private void looks(String where, Vec3 far) {
		int right = 0, wrong = 0, shown = 0, turnedStill = 0, never = 0, buried = 0;
		for (BlockPos head : heads(56)) {
			int made = Archers.turn(level.getBlockState(head)), seen = told.getOrDefault(head, made);
			if (still(head)) {
				never++;
				turnedStill += seen == made ? 0 : 1;
				continue;
			}
			if (Direction.Plane.HORIZONTAL.stream().allMatch(side -> level.getBlockState(head.relative(side)).canOcclude())) {
				buried++;
				continue;
			}
			if (seen < 0) {
				shown++;
				continue;
			}
			int want = far == null ? Archers.way(head.getX() + 0.5, head.getZ() + 0.5, player.getX(), player.getZ()) : Archers.way(head.getX() + 0.5, head.getZ() + 0.5, far.x, far.z);
			int off = Math.floorMod(seen - want, Archers.WAYS);
			if (off <= 1 || off == Archers.WAYS - 1) {
				right++;
			} else {
				wrong++;
				if (wrong <= 6) {
					log("  the head at " + head.toShortString() + " looks " + seen + " and should look " + want + ", was made to look " + made + ", " + (told.containsKey(head) ? "told" : "never told") + ", " + Math.round(Math.sqrt(head.distToCenterSqr(player.position()))) + " blocks off");
				}
			}
		}
		check(right > 40 && wrong * 20 < right && turnedStill == 0, where + ": " + right + " heads look the right way, " + wrong + " do not, " + shown + " are displays, " + Heads.of(level).turning() + " displays in the world, "
			+ never + " never turn and " + turnedStill + " of those did, " + buried + " are in the earth, " + packets + " packets so far");
	}

	// what can be broken

	private void bookend() {
		BlockPos at = BlockPos.betweenClosedStream(sites.subject().offset(-8, -3, -8), sites.subject().offset(8, 5, 8)).map(BlockPos::immutable).filter(each -> Archers.isBookend(level.getBlockState(each))).findFirst().orElse(null);
		if (at == null) {
			bug("there is no bookend by the subject at " + sites.subject().toShortString());
			return;
		}
		go(sites.subject());
		boolean gone = player.gameMode.destroyBlock(at);
		check(!gone && Archers.isBookend(level.getBlockState(at)), "the first one at " + at.toShortString() + " can " + (gone ? "" : "not ") + "be broken");
	}

	private BlockPos farEnd() {
		return sites.nearestBossPlace(land.x, land.z).zone("boss");
	}

	/** He is put there a second after somebody comes near enough to see him. */
	private void otherBookend() {
		BlockPos lair = farEnd();
		BlockPos body = BlockPos.betweenClosedStream(lair.offset(-32, 0, -32), lair.offset(32, 12, 32)).map(BlockPos::immutable).filter(each -> Archers.is(level.getBlockState(each)) && FarBookend.isBody(sites, each)).findFirst().orElse(null);
		if (body == null) {
			bug("there is nobody at the far end at " + lair.toShortString());
		} else {
			check(!player.gameMode.destroyBlock(body) && Archers.is(level.getBlockState(body)), "the far one at " + body.toShortString() + " cannot be broken");
		}
	}

	private List<Mob> risen() {
		return level.getEntitiesOfClass(Mob.class, new AABB(player.blockPosition()).inflate(40), mob -> mob.isAlive() && mob.entityTags().stream().anyMatch(tag -> tag.endsWith(".ranks_risen")));
	}

	private void hit(boolean still) {
		List<BlockPos> all = heads(still ? 128 : 24);
		BlockPos head = all.stream().filter(each -> still(each) == still && Archers.isLegs(level.getBlockState(each.below(4))) && free(level.getBlockState(each.offset(2, -4, 0)))).findFirst().orElse(null);
		if (head == null) {
			bug("there is no figure " + (still ? "that never turns" : "that turns") + " with room beside it");
			return;
		}
		broken = head.below(Archers.HEAD_LAYER);
		if (still) {
			go(near(broken.offset(6, 1, 0), 6));
		}
		boolean did = player.gameMode.destroyBlock(head.below(3));
		check(did, "hit a figure at " + broken.toShortString() + " that " + (still ? "never turned" : "turns") + ", " + Math.round(Math.sqrt(broken.distToCenterSqr(player.position()))) + " blocks off");
	}

	private void gone() {
		long left = BlockPos.betweenClosedStream(broken.offset(-1, 0, -1), broken.offset(1, 5, 1)).filter(each -> Archers.is(level.getBlockState(each))).count();
		check(left == 0, left + " parts of the figure are left at " + broken.toShortString());
	}

	private void gotUp() {
		gone();
		List<Mob> up = risen();
		check(up.size() >= 3 && up.size() <= 4, up.size() + " of the ones beside it got up: " + up.stream().map(mob -> mob.getName().getString() + " at " + mob.blockPosition().toShortString() + (mob.getTarget() == player ? " after the visitor" : "")).toList());
		up.forEach(mob -> Damage.deal(mob, player, Hit.trueDamage(1e9).ignoringIFrames()));
	}

	private void inside() {
		gone();
		List<ItemEntity> found = level.getEntitiesOfClass(ItemEntity.class, new AABB(broken).inflate(5));
		check(!found.isEmpty() && risen().isEmpty(), "in it were " + found.stream().map(each -> each.getItem().getCount() + " " + each.getItem().getHoverName().getString()).toList() + ", " + risen().size() + " got up");
	}

	// the corners

	/** Walks up to every corner the crew left something in and looks whether its book is on the stand and its boxes are full. */
	private void corners() {
		for (Object nook : (List<?>) call("nooks", land)) {
			BlockPos low = (BlockPos) part(nook, "low");
			int wide = (int) part(nook, "wide"), high = (int) part(nook, "high"), deep = (int) part(nook, "deep");
			String title = (String) part(nook, "title");
			steps.addFirst(new Step("what is in " + title, 1, () -> {
				int books = 0, boxes = 0, bare = 0;
				for (BlockPos at : BlockPos.betweenClosed(low, low.offset(wide - 1, high - 1, deep - 1))) {
					if (level.getBlockEntity(at) instanceof LecternBlockEntity stand) {
						books += stand.hasBook() ? 1 : 0;
						bare += stand.hasBook() ? 0 : 1;
					} else if ((level.getBlockState(at).is(Blocks.BARREL) || level.getBlockState(at).is(Blocks.CHEST)) && level.getBlockEntity(at) instanceof Container box) {
						boxes += box.isEmpty() ? 0 : 1;
						bare += box.isEmpty() ? 1 : 0;
					}
				}
				check(books > 0 && bare == 0, title + " at " + low.toShortString() + ": " + books + " books, " + boxes + " full boxes, " + bare + " stands and boxes with nothing on or in them");
			}));
			steps.addFirst(new Step("walking up to " + title, 50, () -> go(near(low.offset(wide / 2, 0, deep / 2), 12))));
		}
	}
}
