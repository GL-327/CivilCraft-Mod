package com.civilcraft.world.copies.kinds;

import com.civilcraft.core.Ids;
import com.civilcraft.core.config.Config;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.piece.CrossingFar;
import com.civilcraft.world.copies.piece.Elephant;
import com.mojang.math.Transformation;
import eu.pb4.polymer.virtualentity.api.ElementHolder;
import eu.pb4.polymer.virtualentity.api.attachment.ManualAttachment;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.stream.IntStream;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomModelData;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * What one person on Java sees of the column of E12. The few elephants near them are jointed boards of twenty one pieces, those further off have
 * six and the ones past the land they are sent have one, drawn nearer in the same direction as {@link CrossingFar} draws the wall behind them.
 * Every piece is told where it will be a moment from now and glides there, so all of them walk smoothly for a handful of packets a tick.
 */
final class ProcessionSight {
	/** What the elephants wear, from first to last over and over. */
	private static final int[] DYES = {0xD23A2E, 0x2E62B4, 0xE08A24, 0x2E8A4E, 0x7A3E9C, 0x3A3E52};
	/** How near one has to be to be drawn in all his pieces, and how many are. */
	private static final double NEAR = 100;
	private static final int MOST = 9;
	/** Ticks from one word to the next about each piece: near, further off and far. The glide lasts a little longer, so that nobody is ever seen to wait. */
	private static final int[] EVERY = {8, 12, 20};
	private static final int LONGER = 2;
	/** How often somebody's own elephant is told, so that he never moves under them. */
	private static final int OWN = 2;

	private static final class Shown {
		int how = -1;
		List<ItemDisplayElement> parts = List.of();
	}

	final ServerPlayer viewer;
	private final Procession column;
	private final ElementHolder holder;
	private final Shown[] shown = new Shown[Procession.COUNT];
	private final CrossingWallSight wall;
	private Vec3 anchor;
	private boolean again = true;

	ProcessionSight(ServerPlayer viewer, Procession column) {
		this.viewer = viewer;
		this.column = column;
		this.anchor = viewer.position();
		for (int i = 0; i < shown.length; i++) {
			shown[i] = new Shown();
		}
		holder = new ElementHolder() {
			@Override
			public boolean startWatching(ServerGamePacketListenerImpl listener) {
				return listener.getPlayer() == viewer && super.startWatching(listener);
			}
		};
		new ManualAttachment(holder, column.level, () -> anchor);
		holder.startWatching(viewer.connection);
		wall = new CrossingWallSight(holder, column.land);
	}

	/** One of the parts from models/item/crossing in a colour that is laid over what of it is dyed. */
	static ItemStack stack(String name, int rgb) {
		ItemStack stack = new ItemStack(Items.PAPER);
		stack.set(DataComponents.ITEM_MODEL, Ids.of("crossing/" + name));
		stack.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of(), List.of(), List.of(), List.of(rgb & 0xFFFFFF)));
		return stack;
	}

	static int dye(int i) {
		return DYES[(i * 5 + i / 6) % DYES.length];
	}

	/** Blocks of land this person is sent each way, less what the fog takes. */
	static double sees(ServerPlayer viewer) {
		int chunks = Math.max(viewer.level().getServer().getPlayerList().getViewDistance(), Config.get().greatCopyChunks);
		return Math.min(chunks, Math.max(2, viewer.requestedViewDistance())) * 16 - 26;
	}

	/** Lays everything anew at the next tick, without a glide. */
	void again() {
		again = true;
	}

	void close() {
		holder.destroy();
	}

	void tick(long now) {
		Vec3 eye = viewer.getEyePosition();
		if (viewer.position().distanceToSqr(anchor) > 48 * 48) {
			anchor = viewer.position();
			again = true;
		}
		double sees = sees(viewer);
		boolean all = again;
		again = false;
		if (all || now % 10 == 0) {
			choose(eye, sees);
		}
		int own = column.howdah.castle(viewer);
		boolean turning = column.edge(0) > 0 || column.edge(4) > 0;
		for (int i = 0; i < shown.length; i++) {
			Shown each = shown[i];
			if (each.how < 0) {
				continue;
			}
			int every = i == own || turning && each.how < 2 ? OWN : EVERY[each.how];
			if (all || (now + i * 3) % every == 0) {
				lay(i, each, eye, sees, all ? 0 : every + (every == OWN ? 1 : LONGER));
			}
		}
		wall.tick(now, viewer, eye, anchor, sees, all);
		holder.tick();
	}

	/** Which of them are drawn in how many pieces from where somebody is now. */
	private void choose(Vec3 eye, double sees) {
		double[] far = new double[shown.length];
		for (int i = 0; i < far.length; i++) {
			Procession.Place p = column.now(i);
			far[i] = p.whole() <= 0 ? Double.MAX_VALUE : p.on(0, 34, 0).distanceTo(eye);
		}
		List<Integer> order = IntStream.range(0, far.length).boxed().sorted(Comparator.comparingDouble(i -> far[i])).toList();
		for (int rank = 0; rank < order.size(); rank++) {
			int i = order.get(rank);
			Shown each = shown[i];
			double slack = each.how == 0 ? 8 : 0;
			int how = far[i] == Double.MAX_VALUE ? -1 : rank < MOST && far[i] < NEAR + slack ? 0 : far[i] < sees - (each.how == 2 ? 6 : 0) ? 1 : 2;
			if (how != each.how) {
				List<ItemDisplayElement> old = each.parts;
				each.how = how;
				each.parts = how < 0 ? List.of() : make(i, how);
				if (how >= 0) {
					// The new ones lie where the old ones are before those go.
					lay(i, each, eye, sees, 0);
				}
				old.forEach(holder::removeElement);
			}
		}
	}

	private List<ItemDisplayElement> make(int i, int how) {
		List<ItemDisplayElement> parts = new ArrayList<>();
		int dye = dye(i);
		if (how == 0) {
			for (Elephant.Part part : Elephant.PARTS) {
				parts.add(part(part.model, part.dyed() ? dye : 0xFFFFFF));
			}
		} else if (how == 1) {
			parts.add(part("mid_body", dye));
			for (int leg = 0; leg < 4; leg++) {
				parts.add(part(leg % 2 == 0 ? "mid_leg_hind" : "mid_leg_fore", 0xFFFFFF));
			}
		} else {
			parts.add(part("far", dye));
		}
		return parts;
	}

	private ItemDisplayElement part(String model, int dye) {
		return holder.addElement(Displays.viewRange(Displays.skyLit(Displays.item(stack(model, dye), Xf.identity().scale(0.001f))), 10));
	}

	/** Tells the pieces of one of them where they will be so many ticks from now. */
	private void lay(int i, Shown each, Vec3 eye, double sees, int ticks) {
		Procession.Place p = column.at(i, ticks);
		double edge = Math.max(column.edge(ticks), 1 - p.whole()), turn = 0;
		if (edge > 0) {
			// Turned to whoever looks at him he is as thick as a board and no more.
			double to = Math.atan2(eye.z - p.at().z, eye.x - p.at().x);
			turn = edge * Math.IEEEremainder(to - p.heading(), Math.PI);
		}
		float thin = p.whole() < 0.12 ? (float) Math.max(0.001, p.whole() / 0.12) : 1;
		double heading = p.heading() + turn;
		Quaternionf stands = Elephant.stands(heading, p.slope());
		if (each.how == 0) {
			Elephant.Pin[] pins = Elephant.pose(p.steps(), (column.level.getGameTime() + ticks) / 20.0);
			for (int k = 0; k < pins.length; k++) {
				Vec3 at = p.at().add(Elephant.place(heading, p.slope(), pins[k].a(), pins[k].h(), pins[k].b() * thin)).subtract(anchor);
				tell(each.parts.get(k), at, new Quaternionf(stands).rotateZ((float) pins[k].turn()), Elephant.SIZE, thin, ticks);
			}
		} else if (each.how == 1) {
			Vec3 body = p.at().add(Elephant.place(heading, p.slope(), 0, 41, 0)).subtract(anchor);
			tell(each.parts.getFirst(), body, stands, 2 * Elephant.SIZE, thin, ticks);
			double[][] feet = Elephant.feet(p.steps());
			for (int leg = 0; leg < 4; leg++) {
				double hip = leg % 2 == 0 ? -10.6 : 8.4;
				Vec3 at = p.at().add(Elephant.place(heading, p.slope(), hip, 20.1, feet[leg][1] * thin)).subtract(anchor);
				tell(each.parts.get(1 + leg), at, new Quaternionf(stands).rotateZ((float) Math.atan2(feet[leg][0] - hip, 20)), 2 * Elephant.SIZE, thin, ticks);
			}
		} else {
			Vec3 middle = p.at().add(Elephant.place(heading, p.slope(), 0, 41, 0));
			double far = middle.distanceTo(eye), nearer = CrossingFar.nearer(far, sees) * 0.985;
			tell(each.parts.getFirst(), eye.add(middle.subtract(eye).scale(nearer)).subtract(anchor), stands, (float) (2 * Elephant.SIZE * nearer), thin, ticks);
		}
	}

	private static void tell(ItemDisplayElement part, Vec3 at, Quaternionf turn, float size, float thin, int ticks) {
		Displays.tween(part, new Transformation(new Vector3f((float) at.x, (float) at.y, (float) at.z), turn, new Vector3f(size, size, size * thin), new Quaternionf()), ticks);
	}
}
