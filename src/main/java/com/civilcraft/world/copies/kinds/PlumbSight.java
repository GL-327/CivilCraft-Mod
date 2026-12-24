package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.Ids;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.FarView;
import com.civilcraft.world.copies.piece.Pyramid;
import com.civilcraft.world.copies.piece.PyramidFar;
import com.civilcraft.world.copies.piece.PyramidLand;
import com.mojang.math.Transformation;
import eu.pb4.polymer.virtualentity.api.ElementHolder;
import eu.pb4.polymer.virtualentity.api.attachment.ManualAttachment;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.DisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomModelData;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * What one person sees of the things in F11 that are too big for the game: the line and its bob in the sky, the part of the pyramid their
 * land does not reach to, and the whole of it at noon. Whatever is far off is drawn nearer in the same direction, because the fog would
 * swallow it where it is. Nobody else is sent any of it. Bedrock is shown the line and the bob in dust.
 */
final class PlumbSight {
	/** Nothing is drawn further off than this. */
	private static final double DRAWN = 110;
	/** The size of the bob: blocks for sixteen of its units. It stands with its point 24 units under its middle and is 44 high. */
	static final float SIZE = 8;
	static final double HIGH = SIZE * 44 / 16.0;
	private static final double POINT = SIZE * 24 / 16.0;
	/** How far back the desert leans in its model. */
	private static final double LEANS = Math.toRadians(60);
	/** How far somebody walks before the sheets are laid anew. */
	private static final double STEP = 1.6;
	/** Ticks between two looks at how much land has come over. */
	private static final int LOOK = 10;
	/** How long the pyramid is finished for, at noon. */
	private static final int NOON = 26;
	private static final int[] SHADE = {0xB9B5AE, 0xD8D5CE, 0xB9B5AE, 0xD8D5CE}, WALLS = {0xEDDED9, 0xC8B8B0, 0xEDDED9, 0xC8B8B0};
	/** What the last light makes of each side, from the east round to the north. The sun goes down in the west. */
	private static final int[] LATE = {0x8A7C94, 0xFFCE74, 0xFFC04A, 0xFFCE74};

	final ServerPlayer viewer;
	private final ServerLevel level;
	private final PyramidLand land;
	private final ElementHolder holder;
	private final BlockDisplayElement line;
	private final ItemDisplayElement bob, shadow, dusk;
	private final List<ItemDisplayElement> sheets = new ArrayList<>();
	private final List<String> looks = new ArrayList<>();
	private List<PyramidFar.Sheet> laid = List.of();
	private Vec3 anchor;
	private @Nullable Vec3 laidFrom;
	/** How far the land reached at the last few looks, how far that lets the sheets go and how far it was when they were laid. */
	private final double[] lately = new double[4];
	private double reach, laidTo;
	private boolean whole, shown, dusky;
	private int age, sun;

	PlumbSight(ServerPlayer viewer, ServerLevel level, PyramidLand land) {
		this.viewer = viewer;
		this.level = level;
		this.land = land;
		this.anchor = viewer.position();
		holder = new ElementHolder() {
			@Override
			public boolean startWatching(ServerGamePacketListenerImpl listener) {
				return listener.getPlayer() == viewer && super.startWatching(listener);
			}
		};
		line = holder.addElement(Displays.viewRange(Displays.skyLit(Displays.block(Blk.of("black_concrete"), Xf.identity().scale(0.001f))), 6));
		bob = holder.addElement(Displays.viewRange(Displays.skyLit(Displays.item(stack("bob", 0xFFFFFF), Xf.identity().scale(0.001f))), 6));
		shadow = holder.addElement(Displays.viewRange(Displays.skyLit(Displays.item(Fx.stack("floor_disc_fill", 0x120C04), Xf.identity().scale(0.001f))), 6));
		dusk = holder.addElement(Displays.viewRange(Displays.skyLit(Displays.item(stack("shade", 0xFFFFFF), Xf.identity().scale(0.001f))), 6));
		new ManualAttachment(holder, level, () -> anchor);
		holder.startWatching(viewer.connection);
	}

	/** One of the parts from models/item/pyramid in a colour that is laid over its own. */
	static ItemStack stack(String name, int rgb) {
		ItemStack stack = new ItemStack(Items.PAPER);
		stack.set(DataComponents.ITEM_MODEL, Ids.of("pyramid/" + name));
		stack.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of(), List.of(), List.of(), List.of(rgb & 0xFFFFFF)));
		return stack;
	}

	/** Blocks of land this person has on the side of the pyramid, less what the fog takes. On top of it, all round. */
	private double sees(Vec3 eye) {
		double[] fan = PyramidFar.fan(local(eye));
		return (fan == null ? FarView.sent(viewer, -Math.PI, Math.PI) : FarView.sent(viewer, fan[0], fan[1])) - 26;
	}

	/** Keeps the sheets where the land ends that somebody has. New land takes their game a moment to build, so they only draw back after that. */
	private void follow(Vec3 eye, boolean moved) {
		double now = sees(eye);
		if (moved) {
			Arrays.fill(lately, now);
		}
		lately[age / LOOK % lately.length] = now;
		reach = Arrays.stream(lately).min().orElse(now);
		if (Math.abs(reach - laidTo) > 8) {
			laidFrom = null;
		}
	}

	private Vec3 local(Vec3 world) {
		return new Vec3(world.x - land.x, world.y - PyramidLand.BASE - 1, world.z - land.z);
	}

	/** One tick. {@code point} is where the point of the bob is, and {@code hangs} says whether it is in the sky at all. */
	void tick(long now, Vec3 point, boolean hangs) {
		Vec3 eye = viewer.getEyePosition();
		boolean moved = viewer.position().distanceToSqr(anchor) > 40 * 40;
		if (moved) {
			anchor = viewer.position();
			laidFrom = null;
		}
		if (moved || age % LOOK == 0) {
			follow(eye, moved || age == 0);
		}
		int noon = (int) Math.floorMod(level.getOverworldClockTime() - 6000, 24000L);
		boolean finished = noon < NOON;
		if (finished != whole) {
			whole = finished;
			laidFrom = null;
			if (finished) {
				noon(eye);
			}
		}
		double far = point.distanceTo(eye);
		int every = far < 170 ? 2 : 4;
		if (moved || age % every == 0) {
			hang(eye, point, far, moved || age == 0 ? 0 : every, hangs);
		}
		if (laidFrom == null || age % 10 == 3 && laidFrom.distanceToSqr(eye) > STEP * STEP || age % 100 == 50 && sunset() != sun) {
			lay(eye);
		}
		if (moved || age % 20 == 10) {
			evening(eye, moved || !dusky ? 0 : 20);
		}
		if (age % 5 == 0 && hangs && Viewers.bedrock(viewer)) {
			dust(eye, point);
		}
		age++;
		holder.tick();
	}

	// the line and the bob

	private void hang(Vec3 eye, Vec3 point, double far, int ticks, boolean hangs) {
		Vec3 pivot = new Vec3(land.x, PyramidLand.BASE + 1 + Pyramid.TOP + PlumbLine.LOW + PlumbLine.LONG, land.z), up = pivot.subtract(point).normalize();
		Vec3 middle = point.add(up.scale(POINT)), top = point.add(up.scale(HIGH));
		boolean seen = hangs && !PyramidFar.hides(local(eye), local(middle));
		Vec3 from = seen ? top : hangs ? clear(eye, top, up) : null;
		if (from == null) {
			if (shown) {
				hide(line);
				hide(bob);
				hide(shadow);
				shown = false;
			}
			return;
		}
		int glide = shown ? ticks : 0;
		shown = true;
		if (seen) {
			double k = Math.min(1, DRAWN / middle.distanceTo(eye));
			Vec3 at = eye.add(middle.subtract(eye).scale(k)).subtract(anchor);
			Displays.tween(bob, Xf.at(at).rotate(new Quaternionf().rotationTo(0, 1, 0, (float) up.x, (float) up.y, (float) up.z)).rotY(level.getGameTime() * 0.35f % 360).scale((float) (SIZE * k)), glide);
		} else {
			hide(bob);
		}
		Vec3 a = near(eye, from), b = near(eye, point.add(up.scale(4000))), way = b.subtract(a);
		// It is as thick as an arm and has to be seen from a mile off, so it is drawn thicker the further away it is.
		double thick = Math.max(0.4, from.distanceTo(eye) * 0.0034) * Math.min(1, DRAWN / from.distanceTo(eye));
		Displays.tween(line, Xf.at(a.add(way.scale(0.5)).subtract(anchor)).aim(way.x, way.y, way.z).scale((float) thick, (float) thick, (float) way.length()).centered(), glide);
		double over = point.y - PyramidLand.BASE - Pyramid.TOP - 1;
		boolean field = eye.y > PyramidLand.BASE + Pyramid.TOP && Math.max(Math.abs(point.x - land.x), Math.abs(point.z - land.z)) < Pyramid.FIELD - 6;
		if (field && far < 200 && over < 70) {
			float wide = (float) (15 * (1 - over / 90));
			Displays.tween(shadow, Xf.at(new Vec3(point.x, PyramidLand.BASE + Pyramid.TOP + 1.07, point.z).subtract(anchor)).rotX(90).scale(wide), glide);
			wind(eye, point);
		} else {
			hide(shadow);
		}
	}

	private static void hide(DisplayElement part) {
		Displays.tween(part, Xf.identity().scale(0.001f), 0);
	}

	private static Vec3 near(Vec3 eye, Vec3 at) {
		return eye.add(at.subtract(eye).scale(Math.min(1, DRAWN / at.distanceTo(eye))));
	}

	/** The lowest place on the line that the pyramid does not hide, or null from inside it. */
	private @Nullable Vec3 clear(Vec3 eye, Vec3 top, Vec3 up) {
		Vec3 from = local(eye);
		if (PyramidFar.hides(from, local(top.add(up.scale(3000))))) {
			return null;
		}
		double low = 0, high = 3000;
		for (int i = 0; i < 12; i++) {
			double at = (low + high) / 2;
			if (PyramidFar.hides(from, local(top.add(up.scale(at))))) {
				low = at;
			} else {
				high = at;
			}
		}
		return top.add(up.scale(high));
	}

	/** A house going by overhead. */
	private void wind(Vec3 eye, Vec3 point) {
		double near = point.distanceTo(eye);
		if (near < 46 && age % 12 == 0) {
			Acts.sound(level, point, "entity.breeze.slide", 2.6, 0.5);
			if (near < 24) {
				Acts.sound(level, point, "item.elytra.flying", 0.5, 0.7);
			}
		}
	}

	/** The line and the bob for those who see no displays: a string of dark dust, and rings of bronze where the bob is. */
	private void dust(Vec3 eye, Vec3 point) {
		Vec3 pivot = new Vec3(land.x, PyramidLand.BASE + 1 + Pyramid.TOP + PlumbLine.LOW + PlumbLine.LONG, land.z), up = pivot.subtract(point).normalize(), middle = point.add(up.scale(POINT)), top = point.add(up.scale(HIGH));
		boolean seen = !PyramidFar.hides(local(eye), local(middle));
		Vec3 from = seen ? top : clear(eye, top, up);
		if (from == null) {
			return;
		}
		double drawn = 44;
		ParticleOptions dark = Viewers.dust(0x2A2018, 2.6f), bronze = Viewers.dust(0xC08A42, 3.2f);
		Vec3 a = eye.add(from.subtract(eye).scale(Math.min(1, drawn / from.distanceTo(eye)))), b = eye.add(up.scale(0.4).add(from.subtract(eye).normalize().scale(0.6)).normalize().scale(drawn * 1.4));
		for (int i = 0; i < 22; i++) {
			Vec3 at = a.lerp(b, (i + age / 5 % 2 * 0.5) / 22);
			level.sendParticles(viewer, dark, true, true, at.x, at.y, at.z, 1, 0, 0, 0, 0);
		}
		if (seen) {
			double k = Math.min(1, drawn / middle.distanceTo(eye));
			for (int i = 0; i < 18; i++) {
				double angle = i * Math.PI * 2 / 6 + age * 0.05, row = i / 6, wide = (row == 0 ? 2.2 : row == 1 ? 5.4 : 3.4) * k;
				Vec3 ring = point.add(up.scale(row == 0 ? 3 : row == 1 ? 11 : 17));
				Vec3 at = eye.add(ring.subtract(eye).scale(k));
				level.sendParticles(viewer, bronze, true, true, at.x + Math.cos(angle) * wide, at.y, at.z + Math.sin(angle) * wide, 1, 0, 0, 0, 0);
			}
		}
	}

	// the pyramid

	/** How far the sun is gone, from 0 by day to 6 when it is about to set. */
	private int sunset() {
		double hour = Math.floorMod(level.getOverworldClockTime(), 24000L);
		return (int) Math.round(Math.clamp(1 - Math.abs(hour - 12100) / 1100, 0, 1) * 6);
	}

	/** At sunset its shadow goes out over the desert. */
	private void evening(Vec3 eye, int glide) {
		Vec3 from = local(eye);
		PyramidFar.Sheet sheet = Viewers.bedrock(viewer) ? null : PyramidFar.shadow(from, Math.floorMod(level.getOverworldClockTime(), 24000L), reach);
		if (sheet != null) {
			Displays.tween(dusk, placed(sheet, from), glide);
		} else if (dusky) {
			hide(dusk);
		}
		dusky = sheet != null;
	}

	private static int mix(int one, int other, double share) {
		int rgb = 0;
		for (int shift = 16; shift >= 0; shift -= 8) {
			int a = one >> shift & 255, b = other >> shift & 255;
			rgb |= (int) Math.round(a + (b - a) * share) << shift;
		}
		return rgb;
	}

	/** One colour laid over another. */
	private static int over(int one, int other) {
		int rgb = 0;
		for (int shift = 16; shift >= 0; shift -= 8) {
			rgb |= (one >> shift & 255) * (other >> shift & 255) / 255 << shift;
		}
		return rgb;
	}

	private void lay(Vec3 eye) {
		laidFrom = eye;
		laidTo = reach;
		sun = sunset();
		Vec3 from = local(eye);
		List<PyramidFar.Sheet> next = Viewers.bedrock(viewer) ? List.of() : new ArrayList<>(PyramidFar.sheets(from, reach, whole));
		if (!next.isEmpty()) {
			next.removeIf(sheet -> sheet.look() == PyramidFar.Look.WALL && behind(eye, from, sheet));
			next.addAll(PyramidFar.plain(from, Math.max(66, reach)));
		}
		for (int i = 0; i < Math.max(next.size(), laid.size()); i++) {
			if (i >= next.size()) {
				hide(sheets.get(i));
				continue;
			}
			PyramidFar.Sheet sheet = next.get(i);
			if (i >= sheets.size()) {
				sheets.add(holder.addElement(Displays.viewRange(Displays.skyLit(Displays.item(ItemStack.EMPTY, Xf.identity().scale(0.001f))), 6)));
				looks.add("");
			}
			int tint = sheet.look().ground() ? 0xFFFFFF : over(sheet.look() == PyramidFar.Look.WALL ? WALLS[sheet.side()] : SHADE[sheet.side()], mix(0xFFFFFF, LATE[sheet.side()], sun / 6.0));
			String look = "far_" + sheet.look().name().toLowerCase(Locale.ROOT) + "#" + tint;
			if (!look.equals(looks.get(i))) {
				looks.set(i, look);
				sheets.get(i).setItem(stack(look.substring(0, look.indexOf('#')), tint));
			}
			boolean same = i < laid.size() && laid.get(i).look() == sheet.look() && laid.get(i).side() == sheet.side() && laid.get(i).nearer() == sheet.nearer()
				&& laid.get(i).along().distanceToSqr(sheet.along()) < 1;
			Displays.tween(sheets.get(i), placed(sheet, from), same ? 10 : 0);
		}
		laid = next;
	}

	/**
	 * The transform that lays a block of a sheet over the place it stands for, leaning as that does. The game lights a sheet by the side of a
	 * block it is nearest to in its model and takes light from all that stand up. The desert's model leans back so far that it counts as a
	 * top, and here it is set upright again.
	 */
	private Transformation placed(PyramidFar.Sheet sheet, Vec3 from) {
		Vec3 corner = sheet.seen(from, 0, 0).add(land.x, PyramidLand.BASE + 1, land.z).subtract(anchor), a = sheet.along().scale(sheet.nearer()), b = sheet.up().scale(sheet.nearer());
		if (!sheet.look().ground()) {
			return Xf.over(corner, a, b);
		}
		Vec3 toward = new Vec3(-b.x, 0, -b.z);
		return new Transformation(new Vector3f((float) corner.x, (float) corner.y, (float) corner.z), new Quaternionf().rotationY((float) Math.atan2(-a.z, a.x)),
			new Vector3f((float) a.length(), (float) (b.y / Math.cos(LEANS)), (float) (toward.length() / Math.sin(LEANS))), new Quaternionf());
	}

	/** Whether a stretch of a ramp is behind a cliff or a dune. */
	private boolean behind(Vec3 eye, Vec3 from, PyramidFar.Sheet sheet) {
		for (double a : new double[] {0.1, 0.5, 0.9}) {
			Vec3 to = sheet.corner().add(sheet.along().scale(a)).add(sheet.up().scale(0.8)), way = to.subtract(from);
			boolean hidden = false;
			for (double far = 20; far < 240 && !hidden; far += 12) {
				Vec3 at = eye.add(way.scale(Math.min(1, far / way.length())));
				hidden = land.surface((int) Math.floor(at.x), (int) Math.floor(at.z)) > at.y;
			}
			if (!hidden) {
				return false;
			}
		}
		return true;
	}

	/** For one second it is finished, all the way up. Whoever stands on the field is inside it. */
	private void noon(Vec3 eye) {
		Acts.sound(level, eye, "block.bell.resonate", 1.4, 0.5);
		Vec3 at = local(eye);
		if (at.y > Pyramid.TOP - 1 && Math.max(Math.abs(at.x), Math.abs(at.z)) < Pyramid.FIELD) {
			Acts.effect(viewer, MobEffects.BLINDNESS, 2.2, 0);
			Acts.sound(level, eye, "block.deepslate.place", 1.4, 0.5);
		}
	}

	void close() {
		holder.destroy();
	}
}
