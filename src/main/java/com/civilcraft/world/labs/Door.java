package com.civilcraft.world.labs;

import com.civilcraft.world.structure.Placer;
import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * One doorway as it is kept: the spec whose markers it is built from, where that spec stands and how it is turned, and how far the
 * rebuild has got. A doorway carried to a base uses the markers of the first wreck with the desk where it was put down, starts from
 * nothing and has its ring one block lower, standing on the floor. {@code only} fixes which copies it may dial, for a doorway such
 * as the one in the Capitol. Null means whatever is on the file of whoever uses the desk.
 */
public final class Door {
	public String id = "";
	public String dimension = "";
	public String spec = "";
	public int x;
	public int y;
	public int z;
	public int rotation;
	public boolean fromNothing;
	public List<Integer> segments = new ArrayList<>();
	public List<Integer> leaves = new ArrayList<>();
	public int coolant;
	public int cable;
	public boolean powered;
	public boolean started;
	public @Nullable String dialled;
	public @Nullable List<String> only;

	private transient @Nullable DoorMarkers markers;
	private transient int sizeX;
	private transient int sizeZ;

	/** The markers from the spec, read once: its doorway {@code markers} or the marks of a doorway hall. Null when the spec is gone or has neither. */
	public @Nullable DoorMarkers markers() {
		if (markers == null) {
			StructureSpec loaded = StructureSpec.load(spec);
			if (loaded == null) {
				return null;
			}
			if (loaded.markers() != null) {
				markers = DoorMarkers.parse(loaded.markers());
			} else if (HallMarks.describes(loaded.marks())) {
				markers = HallMarks.parse(loaded.marks());
			} else {
				return null;
			}
			sizeX = loaded.sizeX();
			sizeZ = loaded.sizeZ();
		}
		return markers;
	}

	/** Where a spec cell stands in the world. */
	public BlockPos at(int[] cell) {
		markers();
		int[] turned = Placer.turn(sizeX, sizeZ, rotation, cell[0], cell[2]);
		return new BlockPos(x + turned[0], y + cell[1], z + turned[1]);
	}

	/** Where a cell of the ring or its leaves stands: one lower in a doorway built from nothing, so the ring stands on the floor. */
	public BlockPos ringAt(int[] cell) {
		return at(cell).below(fromNothing ? 1 : 0);
	}

	public List<BlockPos> segmentCells(int number) {
		return markers().segments().get(number - 1).cells().stream().map(this::ringAt).toList();
	}

	public List<BlockPos> leafCells(int number) {
		return markers().leaves().get(number - 1).stream().map(this::ringAt).toList();
	}

	/** The coolant line from the tank to the ring. Built from nothing, the tank is laid first. */
	public List<BlockPos> coolantCells() {
		List<BlockPos> cells = new ArrayList<>();
		if (fromNothing) {
			markers().tank().forEach(cell -> cells.add(at(cell)));
		}
		markers().coolant().forEach(cell -> cells.add(at(cell)));
		return cells;
	}

	/** The cable from the desk to the ring, in the order it is laid. */
	public List<BlockPos> cableCells() {
		return markers().cable().stream().map(this::at).toList();
	}

	public List<BlockPos> bedCells() {
		return markers().generatorBed().stream().map(this::at).toList();
	}

	public BlockPos desk() {
		return at(markers().desk());
	}

	public Direction deskFacing() {
		Direction facing = Direction.byName(markers().deskFacing());
		facing = facing == null ? Direction.NORTH : facing;
		for (int i = 0; i < (rotation & 3); i++) {
			facing = facing.getClockWise();
		}
		return facing;
	}

	public BlockPos powerPoint() {
		return at(markers().powerPoint());
	}

	/** The middle of the film: halfway between the centre cell and the one behind it, at the middle of the blocks. */
	public Vec3 film() {
		return Vec3.atCenterOf(ringAt(markers().centre())).add(Vec3.atCenterOf(ringAt(markers().centreBehind()))).scale(0.5);
	}

	/** The unit direction the ring faces, through the film. */
	public Vec3 axis() {
		BlockPos a = ringAt(markers().centre());
		BlockPos b = ringAt(markers().centreBehind());
		return new Vec3(b.getX() - a.getX(), 0, b.getZ() - a.getZ());
	}

	/** Across the film, level with the ground. */
	public Vec3 across() {
		Vec3 axis = axis();
		return new Vec3(-axis.z, 0, axis.x);
	}

	/** The middle of one segment, for the lights at start-up. */
	public Vec3 segmentMiddle(int number) {
		List<BlockPos> cells = segmentCells(number);
		Vec3 sum = Vec3.ZERO;
		for (BlockPos cell : cells) {
			sum = sum.add(Vec3.atCenterOf(cell));
		}
		return sum.scale(1.0 / cells.size());
	}

	/** How wide the opening is, from the middle of the film to the inner edge of the ring. */
	public double opening() {
		return Math.max(1.5, (markers().span() - 2) / 2.0);
	}

	public Parts.Progress progress(boolean desk) {
		DoorMarkers m = markers();
		int segmentsLeft = (int) m.toFit(fromNothing).stream().filter(n -> !segments.contains(n)).count();
		return new Parts.Progress(segmentsLeft, Math.max(0, coolantCells().size() - coolant), DoorMarkers.LEAVES - leaves.size(),
			Math.max(0, cableCells().size() - cable), powered, started, desk);
	}
}
