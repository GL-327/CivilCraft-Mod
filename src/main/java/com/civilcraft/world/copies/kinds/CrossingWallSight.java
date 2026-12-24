package com.civilcraft.world.copies.kinds;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.piece.CrossingFar;
import com.civilcraft.world.copies.piece.CrossingLand;
import eu.pb4.polymer.virtualentity.api.ElementHolder;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.phys.Vec3;

/**
 * The part of the great wall of E12 that one person has no blocks of, and the painted mountains that stand round the edge of everything they see. Somebody
 * who has only just come has no blocks of it at all, so the wall is there from the first moment and turns to stone while they look at it.
 */
final class CrossingWallSight {
	/** How far somebody walks before the sheets are laid anew. */
	private static final double STEP = 1.4;
	/** Ticks between two looks at how much of the wall has come over, and for how many of them a sheet stays when all of it has. A game that is sent a mountain needs a while to build it. */
	private static final int LOOK = 10, STAYS = 12;
	/** The painted mountains: how many sheets go once round and how high they stand over the eye and under it, as shares of how far off they are. */
	private static final int ROUND = 16;
	private static final double UP = 0.30, DOWN = 0.16;
	/** The share of what somebody sees that is sure to be sent to them. */
	private static final double REACH = 0.94;

	private final ElementHolder holder;
	private final CrossingLand land;
	private final Map<Integer, ItemDisplayElement> sheets = new HashMap<>();
	private final ItemDisplayElement[] range = new ItemDisplayElement[ROUND];
	/** For how many looks in a row the land of each sheet has been there. */
	private final int[] there = new int[CrossingFar.sheets().size()];
	private Vec3 from = Vec3.ZERO;
	private boolean laid;

	CrossingWallSight(ElementHolder holder, CrossingLand land) {
		this.holder = holder;
		this.land = land;
	}

	private ItemDisplayElement part(String model) {
		return holder.addElement(Displays.viewRange(Displays.skyLit(Displays.item(ProcessionSight.stack(model, 0xFFFFFF), Xf.identity().scale(0.001f))), 10));
	}

	void tick(long now, ServerPlayer viewer, Vec3 eye, Vec3 anchor, double sees, boolean all) {
		boolean first = all || !laid;
		if (!first && now % LOOK != 4) {
			return;
		}
		Vec3 local = eye.subtract(land.x, 0, land.z);
		boolean came = came(viewer, local, sees);
		if (!first && !came && from.distanceToSqr(eye) < STEP * STEP) {
			return;
		}
		int ticks = first ? 0 : 10;
		from = eye;
		laid = true;
		for (CrossingFar.Sheet sheet : CrossingFar.sheets()) {
			ItemDisplayElement shown = sheets.get(sheet.number());
			// Where all of it has blocks there is nothing to draw.
			boolean wanted = there[sheet.number()] < STAYS && sheet.faces(local);
			if (!wanted) {
				if (shown != null) {
					holder.removeElement(shown);
					sheets.remove(sheet.number());
				}
				continue;
			}
			boolean fresh = shown == null;
			if (fresh) {
				shown = part("far_" + sheet.number());
				sheets.put(sheet.number(), shown);
			}
			double nearer = CrossingFar.nearer(sheet.middle().distanceTo(local), sees);
			Vec3 corner = sheet.corner().subtract(local).scale(nearer).add(eye).subtract(anchor);
			Displays.tween(shown, CrossingFar.upright(corner, sheet.along().scale(nearer), sheet.up().scale(nearer)), fresh ? 0 : ticks);
		}
		double far = sees * 0.97;
		for (int i = 0; i < ROUND; i++) {
			boolean fresh = range[i] == null;
			if (fresh) {
				range[i] = part("range_" + i);
			}
			double a = Math.PI * 2 * i / ROUND, b = Math.PI * 2 * (i + 1) / ROUND, wide = far / Math.cos(Math.PI / ROUND);
			// Seen from inside, so that left is where the turn comes from.
			Vec3 left = new Vec3(Math.sin(a), 0, -Math.cos(a)).scale(wide), right = new Vec3(Math.sin(b), 0, -Math.cos(b)).scale(wide);
			Vec3 corner = eye.add(left).add(0, -DOWN * far, 0).subtract(anchor);
			Displays.tween(range[i], CrossingFar.upright(corner, right.subtract(left), new Vec3(0, (UP + DOWN) * far, 0)), fresh ? 0 : ticks);
		}
	}

	/** Looks at which sheets this person has all blocks of. Whether that has changed for one of them. */
	private boolean came(ServerPlayer viewer, Vec3 local, double sees) {
		boolean other = false;
		for (CrossingFar.Sheet sheet : CrossingFar.sheets()) {
			int i = sheet.number(), before = there[i];
			there[i] = sheet.far(local) <= sees * REACH && sent(viewer, sheet) ? Math.min(STAYS, before + 1) : 0;
			other |= before == STAYS != (there[i] == STAYS);
		}
		return other;
	}

	private boolean sent(ServerPlayer viewer, CrossingFar.Sheet sheet) {
		ChunkMap map = viewer.level().getChunkSource().chunkMap;
		int wide = (int) Math.ceil(sheet.along().horizontalDistance() / 12), deep = (int) Math.ceil(sheet.up().horizontalDistance() / 12);
		for (int i = 0; i <= wide; i++) {
			for (int j = 0; j <= deep; j++) {
				Vec3 at = sheet.corner().add(sheet.along().scale(i / (double) wide)).add(sheet.up().scale(deep == 0 ? 0 : j / (double) deep));
				int x = SectionPos.blockToSectionCoord(at.x + land.x), z = SectionPos.blockToSectionCoord(at.z + land.z);
				if (!map.isChunkTracked(viewer, x, z) || map.getChunkToSend(ChunkPos.pack(x, z)) == null) {
					return false;
				}
			}
		}
		return true;
	}
}
