package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.Tester;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopySites;
import com.civilcraft.world.copies.CopyWorlds;
import com.civilcraft.world.copies.Masonry;
import com.civilcraft.world.copies.piece.HaulWay;
import com.civilcraft.world.copies.piece.Pyramid;
import com.civilcraft.world.copies.piece.PyramidFar;
import com.civilcraft.world.copies.piece.PyramidLand;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.BundlePacket;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.game.ClientboundAddEntityMotionPacket;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.network.protocol.game.ClientboundLevelParticlesPacket;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.entity.SignTextSlot;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ServerLevelData;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * What only the great pyramid does, on a running server and without a client: a stone is hauled up and laid, a course opens a store, the board
 * at the camp says so, a stone that is let go of runs home, one that is tied stays, whoever stands about is pushed the way down lies and the
 * river climbs. Runs only when {@code CC_PYRAMID} is set.
 */
public class PyramidOnServerTest {
	private static final String TAG = "[pyramid] ";

	private record Step(String what, BooleanSupplier act) {
	}

	private final Deque<Step> steps = new ArrayDeque<>();
	private final List<String> bugs = new ArrayList<>();
	private final Set<Long> forced = new HashSet<>();
	private int ticks, pushes, waters, speeds, made, dust, sounds, unseen;
	private final List<Vec3> ways = new ArrayList<>();
	private final Set<BlockPos> changed = new HashSet<>();
	private ServerLevel level;
	private PyramidLand land;
	private ServerPlayer player;
	private EmbeddedChannel channel;
	private final Map<String, Object> kept = new HashMap<>();

	private static void log(String line) {
		System.out.println(TAG + line);
	}

	private void check(boolean good, String line) {
		if (good) {
			log("ok " + line);
		} else {
			bugs.add(line);
			log("BUG " + line);
		}
	}

	/** Runs something once. */
	private void once(String what, Runnable act) {
		steps.add(new Step(what, () -> {
			act.run();
			return true;
		}));
	}

	/** Runs something every tick until it says that it is done, or for so many ticks at the most. */
	private void until(String what, int most, BooleanSupplier act) {
		steps.add(new Step(what, () -> {
			if (act.getAsBoolean()) {
				return true;
			}
			if (ticks >= most) {
				check(false, what + " took more than " + most + " ticks");
				return true;
			}
			return false;
		}));
	}

	private void pause(int length) {
		steps.add(new Step("a pause", () -> ticks >= length));
	}

	private static Object field(Object of, String name) {
		try {
			Field field = of.getClass().getDeclaredField(name);
			field.setAccessible(true);
			return field.get(of);
		} catch (ReflectiveOperationException e) {
			throw new IllegalStateException(e);
		}
	}

	private Object haul() {
		List<?> hauls = (List<?>) field(Courses.of(level), "hauls");
		return hauls.isEmpty() ? null : hauls.getFirst();
	}

	private Vec3 world(Vec3 local) {
		return local.add(land.x, PyramidLand.BASE + 1, land.z);
	}

	private void load(Vec3 at, int reach) {
		for (int cx = (int) Math.floor(at.x) - reach >> 4; cx <= (int) Math.floor(at.x) + reach >> 4; cx++) {
			for (int cz = (int) Math.floor(at.z) - reach >> 4; cz <= (int) Math.floor(at.z) + reach >> 4; cz++) {
				if (forced.add(ChunkPos.pack(cx, cz))) {
					level.getChunk(cx, cz);
					level.setChunkForced(cx, cz, true);
				}
			}
		}
	}

	private void to(Vec3 at) {
		load(at, 20);
		player.teleportTo(at.x, at.y, at.z);
	}

	/** Keeps the one person a rope's length ahead of the stone they haul. */
	private void walk() {
		Object haul = haul();
		if (haul == null) {
			return;
		}
		HaulWay way = (HaulWay) field(haul, "way");
		double s = (double) field(haul, "s");
		to(world(way.at(Math.min(way.length() + 7, s + 8.4))).add(0, 0.6, 0));
	}

	private BlockPos sledge(int ramp, int k) {
		int[] at = Pyramid.onSledge(ramp, k, 0, 2);
		return land.pyramid.at(at[0], Pyramid.stand(Pyramid.along(k)) + 3, at[1]);
	}

	/** What every block about a sledge is. */
	private Map<BlockPos, BlockState> about(int ramp, int k) {
		Map<BlockPos, BlockState> all = new HashMap<>();
		BlockPos middle = sledge(ramp, k);
		load(Vec3.atCenterOf(middle), 32);
		BlockPos.betweenClosed(middle.offset(-9, -4, -9), middle.offset(9, 5, 9)).forEach(at -> all.put(at.immutable(), level.getBlockState(at)));
		return all;
	}

	private void read() {
		for (Object out; (out = channel.readOutbound()) != null; ) {
			take(out);
		}
	}

	private void take(Object out) {
		if (out instanceof ClientboundBlockUpdatePacket update) {
			changed.add(update.getPos());
		}
		if (out instanceof BundlePacket<?> bundle) {
			bundle.subPackets().forEach(this::take);
		} else if (out instanceof ClientboundAddEntityMotionPacket push) {
			pushes++;
			ways.add(push.impulse().normalize());
		} else if (out instanceof ClientboundSetEntityMotionPacket told && told.id() == player.getId()) {
			speeds++;
		} else if (out instanceof ClientboundBlockUpdatePacket update && update.getBlockState().getBlock() instanceof LiquidBlock) {
			waters++;
		} else if (out instanceof ClientboundBlockUpdatePacket update && update.getBlockState().is(Blocks.BARRIER)) {
			unseen++;
		} else if (out instanceof ClientboundAddEntityPacket) {
			made++;
		} else if (out instanceof ClientboundLevelParticlesPacket) {
			dust++;
		} else if (out instanceof ClientboundSoundPacket) {
			sounds++;
		}
	}

	private void forget() {
		read();
		pushes = waters = speeds = made = dust = sounds = unseen = 0;
		ways.clear();
		changed.clear();
	}

	private void hour(int ticks) {
		MinecraftServer server = level.getServer();
		server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), "time set " + ticks);
	}

	private Object load(int ramp, int k) {
		return ((Map<?, ?>) field(field(Courses.of(level), "loads"), "loads")).get(ramp * 100 + k);
	}

	private Object sight() {
		return ((Map<?, ?>) field(PlumbLine.of(level), "sights")).get(player.getUUID());
	}

	private long tips() {
		return ((List<?>) field(sight(), "laid")).stream().filter(sheet -> ((PyramidFar.Sheet) sheet).look() == PyramidFar.Look.GOLD).count();
	}

	private static void call(Class<?> of, String name, Object... with) {
		for (Method method : of.getDeclaredMethods()) {
			if (method.getName().equals(name) && method.getParameterCount() == with.length) {
				try {
					method.setAccessible(true);
					method.invoke(null, with);
					return;
				} catch (ReflectiveOperationException e) {
					throw new IllegalStateException(e);
				}
			}
		}
		throw new IllegalStateException(name);
	}

	/** Goes into every corner somebody left something in, one after the other, and says when it has been in all of them. */
	private boolean corners(int[] at) {
		try {
			Method all = GreatPyramid.class.getDeclaredMethod("nooks", PyramidLand.class);
			all.setAccessible(true);
			List<?> nooks = (List<?>) all.invoke(null, land);
			if (at[0] >= nooks.size()) {
				log("there are " + nooks.size() + " corners with " + at[2] + " boxes and " + at[3] + " books");
				return true;
			}
			Object nook = nooks.get(at[0]);
			BlockPos low = (BlockPos) field(nook, "low"), high = (BlockPos) field(nook, "high");
			if (at[1]++ == 0) {
				to(Vec3.atBottomCenterOf(new BlockPos((low.getX() + high.getX()) / 2, low.getY(), (low.getZ() + high.getZ()) / 2)));
			} else if (at[1] > 26) {
				int full = 0, books = 0, empty = 0;
				for (BlockPos each : BlockPos.betweenClosed(low, high)) {
					if (level.getBlockEntity(each) instanceof LecternBlockEntity stand) {
						books += stand.getBook().isEmpty() ? 0 : 1;
					} else if (level.getBlockEntity(each) instanceof Container inside) {
						full += inside.isEmpty() ? 0 : 1;
						empty += inside.isEmpty() ? 1 : 0;
					}
				}
				boolean written = !((List<?>) field(nook, "pages")).isEmpty();
				at[2] += full;
				at[3] += books;
				if (full == 0 || written && books == 0) {
					check(false, "corner " + at[0] + " at " + low + " has " + full + " full boxes, " + empty + " empty ones and " + books + " books");
				}
				at[0]++;
				at[1] = 0;
			}
			return false;
		} catch (ReflectiveOperationException e) {
			throw new IllegalStateException(e);
		}
	}

	@GameTest(maxTicks = 30000)
	public void aStoneIsHauledUpAndACourseIsLaid(GameTestHelper helper) {
		if (System.getenv("CC_PYRAMID") == null) {
			helper.succeed();
			return;
		}
		MinecraftServer server = helper.getLevel().getServer();
		Copy copy = Copies.byLabel("F11");
		int ramp = 1, near = 1;
		int[] corner = new int[4];
		double[] slid = new double[2];
		once("opening", () -> {
			level = CopyWorlds.level(copy);
			CopySites sites = CopyWorlds.sites(copy);
			land = (PyramidLand) land(copy);
			log("pyramid at " + land.x + " " + land.z + ", arrival " + sites.arrival());
			Courses.Book book = Courses.book();
			kept.put("stones", book.stones.clone());
			book.stones = new int[] {3, 0, 0, 0};
			book.away.clear();
			book.tied.clear();
			book.filled.clear();
			book.hands.clear();
			book.laid.clear();
			player = join(server, world(new HaulWay(ramp, 0).at(HaulWay.begin(Pyramid.along(near)) + 8)));
			to(world(new HaulWay(ramp, 0).at(HaulWay.begin(Pyramid.along(near)) + 8)).add(0, 0.6, 0));
		});
		until("waking up", 80, () -> Courses.of(level) != null && PlumbLine.of(level) != null);
		once("taking a rope", () -> {
			kept.put("before", about(ramp, near));
			check(!level.getBlockState(sledge(ramp, near)).isAir(), "a stone stands on the ramp, " + level.getBlockState(sledge(ramp, near)));
			check(Courses.of(level).click(player, sledge(ramp, near)) && Courses.of(level).hauls(player), "a click takes its rope");
			check(level.getBlockState(sledge(ramp, near)).isAir(), "and it is on its way");
			check(!Courses.of(level).click(player, sledge(ramp, near + 1)), "with one rope in hand there is no second");
		});
		until("hauling it to the top", 3000, () -> {
			walk();
			boolean up = Courses.book().stones[ramp] == 1;
			if (up) {
				log("it took " + ticks + " ticks from " + Pyramid.along(near) + " to the field");
			}
			return up;
		});
		pause(70);
		once("the stone", () -> {
			boolean lies = land.pyramid.field().laid(ramp, 0).entrySet().stream().allMatch(each -> level.getBlockState(land.pyramid.at(each.getKey().getX(), each.getKey().getY(), each.getKey().getZ())) == each.getValue());
			check(lies, "it lies on its stack");
			check(Courses.laid() == 1 && Courses.openFor(0) == 1 && Courses.openFor(1) == 0, "course 1 is laid and store 1 may open");
			check(Courses.book().hands.get(1).contains("pyramid-visitor"), "and it says who laid it");
			Vec3 door = Vec3.atCenterOf(land.pyramid.inside().storeDoor(0));
			load(door, 40);
			check(!level.getBlockState(land.pyramid.inside().storeDoor(0)).isAir(), "the store is still shut");
			to(new Vec3(land.x + 0.5, door.y - 0.5, door.z + 3));
		});
		pause(110);
		once("the store", () -> {
			check(level.getBlockState(land.pyramid.inside().storeDoor(0)).isAir(), "the store has opened for somebody who came by");
			check(!level.getBlockState(land.pyramid.inside().storeDoor(1)).isAir(), "and the one across the street has not");
			BlockPos[] box = land.pyramid.inside().storeBox(0);
			int full = 0;
			for (BlockPos at : BlockPos.betweenClosed(box[0], box[1])) {
				full += level.getBlockEntity(at) instanceof Container inside && !inside.isEmpty() ? 1 : 0;
			}
			check(full >= 2, "there are " + full + " full boxes in it");
			to(Vec3.atBottomCenterOf(land.pyramid.camp().low().offset(5, 0, 10)));
		});
		pause(60);
		once("the camp", () -> {
			List<BlockPos> signs = land.pyramid.camp().signs();
			List<String> texts = new ArrayList<>();
			for (BlockPos at : signs) {
				texts.add(level.getBlockEntity(at) instanceof SignBlockEntity sign ? sign.getText(SignTextSlot.FRONT).getMessages(false).stream().map(row -> row.getString()).filter(row -> !row.isBlank()).collect(java.util.stream.Collectors.joining(" ")) : "NO SIGN");
			}
			String said = String.join(" / ", texts);
			log("the board: " + said);
			check(said.contains("COURSES LAID 1") && said.contains("pyramid-visitor") && !said.contains("NO SIGN"), "the board counts it");
			BlockPos low = land.pyramid.camp().low();
			boolean book = false;
			int boxes = 0;
			for (BlockPos at : BlockPos.betweenClosed(low, low.offset(17, 6, 17))) {
				book |= level.getBlockEntity(at) instanceof LecternBlockEntity stand && !stand.getBook().isEmpty();
				boxes += level.getBlockEntity(at) instanceof Container inside && !inside.isEmpty() ? 1 : 0;
			}
			check(book && boxes > 0, "the camp has its book and " + boxes + " full boxes");
			check(Courses.of(level).click(player, sledge(0, Pyramid.CAMP_SLEDGE)) && !Courses.of(level).hauls(player), "nobody takes the crew's own");
			to(world(new HaulWay(2, 0).at(HaulWay.begin(Pyramid.along(4)) + 8)).add(0, 0.6, 0));
		});
		pause(30);
		once("another rope", () -> {
			kept.put("before", about(2, 4));
			check(Courses.of(level).click(player, sledge(2, 4)), "another rope is taken");
		});
		until("hauling it a little way", 900, () -> {
			walk();
			Object haul = haul();
			return haul != null && (double) field(haul, "s") > HaulWay.begin(Pyramid.along(4)) + 30;
		});
		once("tying it", () -> {
			Object haul = haul();
			double s = (double) field(haul, "s");
			BlockPos post = post(2, s);
			check(post != null && Courses.of(level).click(player, post) && haul() == null, "a post takes the rope");
			check(Courses.book().tied.size() == 1, "and it is written down");
			Vec3 at = world(new HaulWay(2, 0).at(Math.round(s)));
			check(!level.getBlockState(BlockPos.containing(at.add(0, 2.5, 0))).isAir(), "the stone stands there in blocks, " + level.getBlockState(BlockPos.containing(at.add(0, 2.5, 0))));
			check(Courses.of(level).click(player, BlockPos.containing(at.add(0, 2.5, 0))) && haul() != null && Courses.book().tied.isEmpty(), "and can be taken up again");
			check(level.getBlockState(BlockPos.containing(at.add(0, 2.5, 0))).isAir(), "which leaves the ramp bare");
			to(player.position().add(0, 0, 0));
		});
		once("letting go", () -> to(world(new HaulWay(2, 0).at(HaulWay.begin(Pyramid.along(4)) + 90)).add(0, 0.6, 0)));
		until("running home", 6000, () -> haul() == null);
		once("home", () -> {
			@SuppressWarnings("unchecked")
			Map<BlockPos, BlockState> before = (Map<BlockPos, BlockState>) kept.get("before"), now = about(2, 4);
			List<String> other = before.entrySet().stream().filter(each -> now.get(each.getKey()) != each.getValue()).map(each -> each.getKey() + " was " + each.getValue() + " is " + now.get(each.getKey())).limit(6).toList();
			check(other.isEmpty(), "the ramp is as it was " + other);
			to(world(new Vec3(40, 0, PyramidLand.RIVER - PyramidLand.WATER - 5)));
		});
		pause(40);
		once("listening", () -> {
			BlockPos here = player.blockPosition();
			player.teleportTo(here.getX() + 0.5, level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, here.getX(), here.getZ()), here.getZ() + 0.5);
			forget();
		});
		until("two swings", PlumbLine.PERIOD + 20, () -> {
			player.setOnGround(true);
			read();
			return ticks >= PlumbLine.PERIOD;
		});
		once("the lean", () -> {
			read();
			check(pushes > 200, "somebody by the river was pushed " + pushes + " times in one swing");
			check(waters > 100, "and saw the river come up in " + waters + " blocks");
			player.setShiftKeyDown(true);
		});
		pause(3);
		once("what was still on its way", this::forget);
		until("crouching", PlumbLine.PERIOD + 20, () -> {
			read();
			return ticks >= PlumbLine.PERIOD;
		});
		once("holding on", () -> check(pushes == 0, "crouching holds, " + pushes + " pushes"));
		once("the look of it on Bedrock", () -> {
			player.setShiftKeyDown(false);
			call(Viewers.class, "togglePreview", player);
			forget();
		});
		until("a swing on Bedrock", PlumbLine.PERIOD + 20, () -> {
			read();
			return ticks >= PlumbLine.PERIOD;
		});
		once("on Bedrock", () -> {
			check(pushes == 0 && speeds > 100, "there somebody is given " + speeds + " new speeds and " + pushes + " pushes");
			check(dust > 4000 && waters > 100, "and sees the bob in " + dust + " puffs of dust and the river in " + waters + " blocks");
			call(Viewers.class, "togglePreview", player);
			to(world(new Vec3(Pyramid.FIELD - 0.6, Pyramid.TOP, 20)));
		});
		pause(40);
		once("the edge", () -> {
			check(level.getBlockState(player.blockPosition().below()).canOcclude() && level.getBlockState(player.blockPosition().east().below()).isAir(), "somebody stands at the edge of the field, " + player.position());
			forget();
		});
		until("a swing at the edge", PlumbLine.PERIOD + 20, () -> {
			read();
			return ticks >= PlumbLine.PERIOD;
		});
		once("at the edge", () -> {
			double most = ways.stream().mapToDouble(way -> way.x).max().orElse(0);
			check(pushes > 100, "there they are pushed " + pushes + " times");
			check(most * 2.6 < 0.65, "and never over it, the most to that side is " + most);
			hour(12300);
		});
		pause(50);
		once("the evening", () -> {
			check((boolean) field(sight(), "dusky"), "in the evening the shadow of it is drawn");
			to(world(new Vec3(-900, 0, 40)));
			hour(5000);
		});
		pause(60);
		once("noon", () -> {
			check(tips() == 0, "it has no tip before noon");
			hour(6000);
		});
		pause(12);
		once("finished", () -> {
			check(tips() > 0, "at noon it is finished");
			hour(6100);
		});
		pause(12);
		once("not finished", () -> {
			check(tips() == 0, "and then it is not");
			to(world(new HaulWay(1, 0).at(HaulWay.begin(Pyramid.along(9)) - 8)).add(0, 0.6, 0));
		});
		pause(60);
		once("a rope goes tight", () -> {
			forget();
			call(GreatPyramid.class, "strain", player, level, land);
		});
		pause(80);
		once("a tight rope", () -> {
			read();
			check(made >= 2 && sounds >= 4, "a rope goes tight in " + made + " parts with " + sounds + " sounds");
			forget();
			call(GreatPyramid.class, "footprints", player, level, land, land.pyramid.way(player.getX() - land.x, player.getZ() - land.z));
		});
		pause(110);
		once("footprints", () -> {
			read();
			check(made >= 14 && sounds >= 12, "and " + made + " footprints go up with " + sounds + " sounds");
		});
		once("a long way off", () -> to(world(new HaulWay(1, 0).at(HaulWay.begin(Pyramid.along(9)) + 200)).add(0, 0.6, 0)));
		pause(30);
		once("beside a sledge", () -> {
			check(load(1, 9) == null, "far from a sledge its stone is forgotten");
			forget();
			to(world(new HaulWay(1, 0).at(HaulWay.begin(Pyramid.along(9)) + 8)).add(0, 0.6, 0));
		});
		until("a stone slides", PlumbLine.PERIOD + 20, () -> {
			read();
			Object load = load(1, 9);
			if (load != null) {
				slid[0] = Math.min(slid[0], (double) field(load, "off"));
				slid[1] = Math.max(slid[1], (double) field(load, "off"));
			}
			return ticks >= PlumbLine.PERIOD;
		});
		once("the stones on their sledges", () -> {
			check(slid[0] == -Loads.PLAY && slid[1] == Loads.PLAY, "a stone slides from " + slid[0] + " to " + slid[1] + " on its sledge");
			check(unseen >= 75 && unseen % 75 == 0 && made >= 1, "for somebody near " + unseen + " blocks go and " + made + " things come");
			BlockPos stone = sledge(1, 9);
			check(level.getBlockState(stone).is(Blk.of("cc:pyramid_casing").getBlock()) || level.getBlockState(stone).is(Blk.of("cc:pyramid_core").getBlock()), "and the blocks are all there, " + level.getBlockState(stone));
			check(Courses.of(level).click(player, stone) && Courses.of(level).hauls(player), "a stone that has slid can be taken");
		});
		pause(4);
		once("which takes it away", () -> check(load(1, 9) == null, "then nothing slides there"));
		once("and away from there", () -> to(world(new HaulWay(1, 0).at(HaulWay.begin(Pyramid.along(9)) + 90)).add(0, 0.6, 0)));
		until("running home again", 6000, () -> haul() == null);
		until("every corner", 2000, () -> corners(corner));
		once("the level", () -> {
			BlockPos around = land.pieces().getFirst().zone("subject");
			to(Vec3.atBottomCenterOf(around));
			BlockPos stands = null;
			for (BlockPos at : BlockPos.betweenClosed(around.offset(-5, -2, -5), around.offset(5, 4, 5))) {
				stands = Masonry.isLevel(level.getBlockState(at)) ? at.immutable() : stands;
			}
			check(stands != null, "the level stands before " + around);
			if (stands != null) {
				UseBlockCallback.EVENT.invoker().interact(player, level, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(stands), net.minecraft.core.Direction.UP, stands, false));
			}
		});
		pause(170);
		once("a finger on it", () -> {
			check((double) field(PlumbLine.of(level), "swings") == 0 && PlumbLine.at(level, player.position()).length() < 0.001, "with a finger on it down stays where it is");
			to(player.position().add(0, 0, -14));
		});
		pause(200);
		once("let go", () -> check((double) field(PlumbLine.of(level), "swings") > 0.95, "and it swings again when they walk away"));
		once("back to the river", () -> to(world(new Vec3(40, 0, PyramidLand.RIVER - PyramidLand.WATER - 5))));
		pause(40);
		once("what it costs", this::cost);
		once("beside another sledge", () -> to(world(new HaulWay(2, 0).at(HaulWay.begin(Pyramid.along(6)) + 8)).add(0, 0.6, 0)));
		until("its stone slides", PlumbLine.PERIOD + 20, () -> load(2, 6) != null && !((Map<?, ?>) field(load(2, 6), "seen")).isEmpty() && ticks > 40);
		once("dying there", () -> {
			forget();
			// The way the game does it when they click the button: a new body on the same connection.
			var line = player.connection;
			player = line.player = server.getPlayerList().respawn(player, false, Entity.RemovalReason.KILLED);
		});
		pause(10);
		once("at home again", () -> {
			read();
			BlockPos stone = sledge(2, 6);
			check(player.level() != level && load(2, 6) == null, "somebody who died beside a stone comes back in " + player.level().dimension().identifier());
			check(changed.stream().noneMatch(at -> at.closerThan(stone, 6)), "and none of its " + changed.size() + " blocks comes after them");
		});

		helper.onEachTick(() -> {
			if (steps.isEmpty()) {
				if (player != null) {
					Courses.book().stones = (int[]) kept.get("stones");
					server.getPlayerList().remove(player);
					player = null;
					forced.forEach(chunk -> level.setChunkForced(ChunkPos.unpack(chunk).x(), ChunkPos.unpack(chunk).z(), false));
				}
				log(bugs.isEmpty() ? "all of it works" : bugs.size() + " BUGS: " + bugs);
				if (bugs.isEmpty()) {
					helper.succeed();
				} else {
					helper.fail(net.minecraft.network.chat.Component.literal(bugs.toString()));
				}
				return;
			}
			Step step = steps.peek();
			ticks++;
			if (player != null) {
				// Somebody at the other end would say that they have got the land they were sent.
				player.connection.chunkSender.onChunkBatchReceivedByClient(64);
			}
			boolean done;
			try {
				done = step.act.getAsBoolean();
			} catch (RuntimeException | Error thrown) {
				thrown.printStackTrace();
				check(false, step.what + " threw " + thrown);
				done = true;
			}
			if (done) {
				steps.poll();
				ticks = 0;
			}
		});
	}

	/** How long a tick of everything that hangs, leans and is hauled here takes with one person by the river, over one whole swing. */
	private void cost() {
		try {
			Method tick = PlumbLine.class.getDeclaredMethod("tick");
			tick.setAccessible(true);
			PlumbLine line = PlumbLine.of(level);
			ServerLevelData clock = (ServerLevelData) level.getLevelData();
			player.setShiftKeyDown(false);
			long now = level.getGameTime(), all = 0;
			long[] each = new long[PlumbLine.PERIOD];
			for (int i = 1; i <= 2 * PlumbLine.PERIOD; i++) {
				clock.setGameTime(now + i);
				long from = System.nanoTime();
				tick.invoke(line);
				long took = System.nanoTime() - from;
				if (i > PlumbLine.PERIOD) {
					all += took;
					each[i - PlumbLine.PERIOD - 1] = took / 1000;
				}
				channel.releaseOutbound();
			}
			clock.setGameTime(now);
			long mean = all / 1000 / PlumbLine.PERIOD;
			java.util.Arrays.sort(each);
			check(mean < 500, "a tick of it takes " + mean + " microseconds, " + each[each.length * 99 / 100] + " in one of a hundred and " + each[each.length - 1] + " at the most");
		} catch (ReflectiveOperationException e) {
			throw new IllegalStateException(e);
		}
	}

	private Object land(Copy copy) {
		try {
			Field field = GreatPyramid.class.getDeclaredField("land");
			field.setAccessible(true);
			return field.get(null);
		} catch (ReflectiveOperationException e) {
			throw new IllegalStateException(e);
		}
	}

	/** The post in the middle of a ramp that is nearest to a place on the way. */
	private BlockPos post(int ramp, double s) {
		Vec3 at = world(new HaulWay(ramp, 0).at(s));
		BlockPos best = null;
		for (BlockPos each : BlockPos.betweenClosed(BlockPos.containing(at.add(-26, -4, -26)), BlockPos.containing(at.add(26, 8, 26)))) {
			BlockState state = level.getBlockState(each);
			if (state.is(Blocks.STRIPPED_OAK_LOG) && state.getValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS) == net.minecraft.core.Direction.Axis.Y && (best == null || each.distToCenterSqr(at) < best.distToCenterSqr(at))) {
				best = each.immutable();
			}
		}
		return best;
	}

	private ServerPlayer join(MinecraftServer server, Vec3 at) {
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "pyramid-visitor"), false);
		ServerPlayer made = new ServerPlayer(server, server.overworld(), cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		channel = new EmbeddedChannel(connection);
		server.getPlayerList().placeNewPlayer(connection, made, cookie);
		made.teleportTo(level, at.x, at.y, at.z, Set.of(), 0, 0, true);
		made.setGameMode(GameType.CREATIVE);
		Tester.set(made.getUUID(), true);
		return made;
	}
}
