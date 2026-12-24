package com.civilcraft.world.copies;

import com.civilcraft.core.Ids;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Ease;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.particles.TrailParticleOption;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomModelData;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.NetherPortalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The light in a doorway and what can be seen through it. Each face is one sprite that the item shader looks through
 * ({@code tools/doorway.py} makes them), so the far side moves behind the frame as somebody walks past it, near things in front of far
 * ones. Bedrock players have no such shader and get a rim and a curtain of motes in the same colour.
 */
public final class Film {
	/** The picture for a doorway that leads back to the server world. */
	public static final String HOME = "home";
	/** For a copy nobody has photographed. */
	private static final String UNKNOWN = "unknown";
	private static final Map<String, Boolean> PICTURES = new ConcurrentHashMap<>();
	private static final float SHUT = 0.02f;

	/** What lies on the far side: a sprite of textures/item/door and the colour of the light round it. */
	public record View(String picture, int colour) {
		public static View of(@Nullable Copy copy) {
			return copy == null ? new View(HOME, Gateway.OPEN_COLOUR) : new View(copy.path(), copy.colour);
		}

		private ItemStack stack(boolean round) {
			String name = PICTURES.computeIfAbsent(picture, each -> Film.class.getResource("/assets/civilcraft/items/door/" + each + ".json") != null) ? picture : UNKNOWN;
			ItemStack stack = new ItemStack(Items.PAPER);
			stack.set(DataComponents.ITEM_MODEL, Ids.of("door/" + name + (round ? "_round" : "")));
			stack.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of(), List.of(), List.of(), List.of(colour & 0xFFFFFF)));
			// The shader knows the time only where an item glints, and it draws no glint on a doorway.
			stack.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true);
			return stack;
		}
	}

	private final Scene scene;
	private final Vec3 offset;
	private final Direction front;
	private final float width;
	private final float height;
	private final boolean round;
	private final ItemDisplayElement[] faces = new ItemDisplayElement[2];
	private View view;

	private Film(Scene scene, Vec3 offset, Direction front, double width, double height, boolean round, View view) {
		this.scene = scene;
		this.offset = offset;
		this.front = front;
		this.width = (float) width;
		this.height = (float) height;
		this.round = round;
		this.view = view;
	}

	/** Hangs a film in a scene, shut to a slit. {@code offset} is the middle of the light and {@code front} the way one of its two faces looks. */
	public static Film hang(Scene scene, Vec3 offset, Direction front, double width, double height, boolean round, View view) {
		Film film = new Film(scene, offset, front, width, height, round, view);
		for (int i = 0; i < 2; i++) {
			film.faces[i] = scene.add(Displays.viewRange(Displays.fullBright(Displays.item(view.stack(round), film.at(i, SHUT, 1))), 2f));
		}
		return film;
	}

	private Xf at(int face, float across, float up) {
		Direction looks = face == 0 ? front : front.getOpposite();
		Vec3 a = looks.getUnitVec3().scale(0.02);
		return Xf.at(offset.add(a)).rotY(180 - looks.toYRot()).scale(width * across, height * up, 1);
	}

	/** Opens from a slit to the whole doorway. */
	public Film open(int ticks) {
		tween(1, 1, ticks);
		return this;
	}

	/** Shuts to a slit. */
	public Film shut(int ticks) {
		tween(SHUT, 1, ticks);
		return this;
	}

	private void tween(float across, float up, int ticks) {
		for (int i = 0; i < 2; i++) {
			scene.tween(faces[i], at(i, across, up), ticks);
		}
	}

	/** Turns the doorway to somewhere else: it shuts, and opens again on the new place. */
	public void turn(View to) {
		shut(5);
		Vec3 middle = scene.pos().add(offset);
		Sfx.play(scene.level(), middle, SoundEvents.RESPAWN_ANCHOR_CHARGE, 1.1f, 0.8f);
		scene.at(scene.age() + 6, () -> {
			view = to;
			for (ItemDisplayElement face : faces) {
				face.setItem(to.stack(round));
			}
			scene.touch();
			Sfx.play(scene.level(), middle, SoundEvents.AMETHYST_BLOCK_RESONATE, 1f, 0.6f);
			burst();
		});
		scene.at(scene.age() + 8, () -> open(9));
	}

	/** Motes thrown out of the doorway on both sides. */
	public void burst() {
		ServerLevel level = scene.level();
		RandomSource random = level.getRandom();
		for (int i = 0; i < 46; i++) {
			Vec3 from = spot(random, 0.95);
			Vec3 out = (random.nextBoolean() ? front : front.getOpposite()).getUnitVec3().scale(1.5 + random.nextDouble() * 3);
			mote(level, from, from.add(out).add((random.nextDouble() - 0.5) * 2.5, (random.nextDouble() - 0.3) * 1.6, (random.nextDouble() - 0.5) * 2.5), 14 + random.nextInt(14), i % 3 == 0 ? Ease.color(view.colour, 0xFFFFFF, 0.5) : view.colour);
		}
	}

	/** A place in the light, {@code far} of the way out to its rim at the most. */
	private Vec3 spot(RandomSource random, double far) {
		double u = random.nextDouble() * 2 - 1, v = random.nextDouble() * 2 - 1;
		if (round) {
			double r = Math.sqrt(random.nextDouble()), a = random.nextDouble() * Math.PI * 2;
			u = Math.cos(a) * r;
			v = Math.sin(a) * r;
		}
		return edge(u * far, v * far);
	}

	/** A point of the doorway's plane, u and v from -1 to 1 across and up. */
	private Vec3 edge(double u, double v) {
		return scene.pos().add(offset).add(front.getClockWise().getUnitVec3().scale(u * width / 2)).add(0, v * height / 2, 0);
	}

	/** A point on the rim, {@code t} from 0 to 1 all the way round. */
	private Vec3 rim(double t) {
		if (round) {
			return edge(Math.cos(t * Math.PI * 2), Math.sin(t * Math.PI * 2));
		}
		double p = (t - Math.floor(t)) * 4;
		double s = (p - Math.floor(p)) * 2 - 1;
		return switch ((int) p) {
			case 0 -> edge(s, -1);
			case 1 -> edge(1, s);
			case 2 -> edge(-s, 1);
			default -> edge(-1, -s);
		};
	}

	private static void mote(ServerLevel level, Vec3 from, Vec3 to, int ticks, int colour) {
		level.sendParticles(new TrailParticleOption(to, 0xFF000000 | colour, ticks), from.x, from.y, from.z, 1, 0, 0, 0, 0);
	}

	/**
	 * Keeps the doorway alive for as long as its scene runs: motes drawn in from the air round it, sparks that jump from the works at
	 * {@code grips} to the rim, a hum, and all of the doorway there is for Bedrock.
	 */
	public Film live(List<Vec3> grips) {
		ServerLevel level = scene.level();
		RandomSource random = level.getRandom();
		scene.every(3, () -> {
			Vec3 to = spot(random, 0.8);
			Vec3 out = (random.nextBoolean() ? front : front.getOpposite()).getUnitVec3().scale(1.2 + random.nextDouble() * 2.6);
			mote(level, rim(random.nextDouble()).add(out).add(0, random.nextDouble() * 0.8, 0), to, 18 + random.nextInt(16), random.nextInt(4) == 0 ? 0xFFFFFF : view.colour);
		});
		if (!grips.isEmpty()) {
			scene.every(17, () -> {
				if (random.nextInt(3) == 0) {
					return;
				}
				Vec3 from = scene.pos().add(grips.get(random.nextInt(grips.size())));
				Vec3 to = null;
				for (int i = 0; i < 6; i++) {
					Vec3 each = rim(random.nextDouble());
					to = to == null || each.distanceToSqr(from) < to.distanceToSqr(from) ? each : to;
				}
				arc(level, from, to);
			});
		}
		scene.every(64, () -> Sfx.play(level, scene.pos().add(offset), SoundEvents.BEACON_AMBIENT, 0.9f, 0.55f));
		scene.every(150, () -> Sfx.play(level, scene.pos().add(offset), SoundEvents.PORTAL_AMBIENT, 0.18f, 0.7f + random.nextFloat() * 0.3f));
		scene.every(4, () -> bedrock(level));
		scene.every(30, () -> curtain(true));
		scene.onEnd(() -> curtain(false));
		return this;
	}

	/**
	 * A Bedrock client draws no film, so it is told that the empty cells of the doorway hold the game's own portal, which swirls and glows
	 * there. The server has nothing in them, and they are told so again when the doorway goes dark.
	 */
	private void curtain(boolean lit) {
		ServerLevel level = scene.level();
		Vec3 middle = scene.pos().add(offset);
		List<ServerPlayer> phones = Viewers.bedrockNear(level, middle);
		if (phones.isEmpty()) {
			return;
		}
		BlockState portal = Blocks.NETHER_PORTAL.defaultBlockState().setValue(NetherPortalBlock.AXIS, front.getClockWise().getAxis());
		Set<BlockPos> cells = new HashSet<>();
		for (double u = -width / 2 + 0.3; u < width / 2; u += 0.5) {
			for (double v = -height / 2 + 0.3; v < height / 2; v += 0.5) {
				if (!round || Math.hypot(u / (width / 2 - 0.3), v / (height / 2 - 0.3)) <= 1) {
					cells.add(BlockPos.containing(middle.add(front.getClockWise().getUnitVec3().scale(u)).add(0, v, 0)));
				}
			}
		}
		for (BlockPos cell : cells) {
			if (level.isLoaded(cell) && level.getBlockState(cell).isAir()) {
				var packet = new ClientboundBlockUpdatePacket(cell, lit ? portal : level.getBlockState(cell));
				phones.forEach(player -> player.connection.send(packet));
			}
		}
	}

	/** A spark that jumps from one place to another by a crooked way. */
	private static void arc(ServerLevel level, Vec3 from, Vec3 to) {
		RandomSource random = level.getRandom();
		Vec3 last = from;
		int joints = 4 + (int) (from.distanceTo(to) * 1.5);
		for (int i = 1; i <= joints; i++) {
			double k = i / (double) joints, stray = i == joints ? 0 : 0.35;
			Vec3 next = from.lerp(to, k).add((random.nextDouble() - 0.5) * stray, (random.nextDouble() - 0.5) * stray * 1.6, (random.nextDouble() - 0.5) * stray);
			Sfx.line(level, last, next, ParticleTypes.ELECTRIC_SPARK, 0.14);
			last = next;
		}
		Sfx.play(level, to, SoundEvents.FIREWORK_ROCKET_TWINKLE, 0.12f, 1.9f);
	}

	private void bedrock(ServerLevel level) {
		if (Viewers.bedrockNear(level, scene.pos().add(offset)).isEmpty()) {
			return;
		}
		RandomSource random = level.getRandom();
		double start = random.nextDouble();
		for (int i = 0; i < 26; i++) {
			Viewers.particle(level, rim(start + i / 26.0), Viewers.dust(view.colour, 1.5f), 1, 0, 0, 0, 0);
		}
		for (int i = 0; i < 14; i++) {
			Viewers.particle(level, spot(random, 0.95), i % 2 == 0 ? ParticleTypes.PORTAL : Viewers.dust(Ease.color(view.colour, 0xFFFFFF, 0.4), 1f), 1, 0, 0, 0, 0);
		}
	}
}
