package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.Rigging;
import com.civilcraft.world.copies.land.Column;
import java.util.BitSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import java.util.function.Function;
import java.util.function.UnaryOperator;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The machine of F12, The First Flight: 300 from tip to tip, two wings one over the other vaned like feathers, a pair of propellers behind
 * them and wire between everything. It has just left the end of its rail and hangs a hand's breadth over the truck that carried it. It
 * never gets any higher, and nobody is on it.
 *
 * <p>It faces south, into the wind. {@link MachineWings} is what it flies on, {@link MachineFrame} what holds it together and down and
 * {@link MachineWorks} what drives it and how to get about on it. All of that is drawn in the machine's own measure: {@code c} back from
 * its middle, {@code h} up from the sand and {@code s} to its left, which is the east.
 */
public final class Machine {
	/** How far it reaches ahead of its middle and behind it, to each side with its ropes, and up. */
	public static final int AHEAD = 112, BEHIND = 84, WIDE = 196, HIGH = 84;
	/** How long the shadow of something one block high is. The light comes in low over the right wing and never gets any higher. */
	public static final double LONG = 2.2;

	/** The blocks it is made of that the game does not have. */
	public record Palette(BlockState vane, BlockState covert, BlockState tip, Function<String, BlockState> low, Function<String, BlockState> high, Function<Rigging.Way, BlockState> wire, Function<Rigging.Way, BlockState> rope,
		Function<Direction.Axis, BlockState> grip, BlockState blade) {
		/** Half a block of the pale cloth, the darker or the dark, for 0, 1 and 2. */
		BlockState half(int tone, boolean top) {
			return (top ? high : low).apply(tone == 0 ? Rigging.VANE : tone == 1 ? Rigging.COVERT : Rigging.TIP);
		}
	}

	/** A box somebody left something in: where it is in the world and which lot of things it is filled with. */
	public record Store(BlockPos at, String lot) {
	}

	/** Its middle, over the rail, and the height of the sand under it. */
	public final int x, z, base;
	private final MachineBoard board;
	private final MachineWorks works;
	private final BitSet shadow;

	public Machine(int x, int z, int base, Palette palette) {
		this.x = x;
		this.z = z;
		this.base = base;
		this.board = new MachineBoard(-AHEAD, BEHIND, 0, HIGH, -WIDE, WIDE);
		this.works = new MachineWorks(board, palette);
		MachineFrame frame = new MachineFrame(board, palette);
		new MachineWings(board, palette).draw();
		frame.draw();
		works.engine();
		works.drive();
		works.cradle();
		works.camera();
		works.ways();
		frame.wires();
		frame.ropes();
		works.blades();
		this.shadow = board.shadow(LONG, state -> state == palette.blade());
		board.turn(turned(palette));
	}

	/** What each block of the drawing is once its nose points south instead of west. */
	private static UnaryOperator<BlockState> turned(Palette palette) {
		Map<BlockState, BlockState> own = new IdentityHashMap<>();
		for (Rigging.Way way : Rigging.Way.values()) {
			own.put(palette.wire().apply(way), palette.wire().apply(way.left()));
			own.put(palette.rope().apply(way), palette.rope().apply(way.left()));
		}
		return state -> state == palette.blade() ? state : own.containsKey(state) ? own.get(state) : state.rotate(Rotation.COUNTERCLOCKWISE_90);
	}

	/** A place on it in the world: back from its middle, up from the sand and to its left. */
	public BlockPos at(int c, int h, int s) {
		return new BlockPos(x + s, base + h, z - c);
	}

	/** Whether its shadow lies on flat sand at a spot, given in its own measure. */
	public boolean shades(int c, int s) {
		int wide = shadow(), i = c + AHEAD, k = s + WIDE;
		return i >= 0 && i <= AHEAD + BEHIND && k >= 0 && k < wide && shadow.get(i * wide + k);
	}

	private static int shadow() {
		return 2 * WIDE + 1 + (int) Math.ceil((HIGH + 1) * LONG) + 1;
	}

	/** The machine as a set piece. {@code floor} lays what is on the sand under it, once that is level. */
	public SetPiece piece(Consumer<Column> floor) {
		int[] hand = works.hand;
		return SetPiece.at("The Machine", x, z, base).sheer()
			.add(new Rect(x, z + (AHEAD - BEHIND) / 2, 2 * WIDE + 1, AHEAD + BEHIND + 1).reaches(0, HIGH).section((c, at) -> {
				floor.accept(c);
				board.lay(c, z - c.z, c.x - x, base);
			}))
			.zone("subject", hand[2], hand[1], -hand[0])
			.build();
	}

	/** Where somebody's things are. */
	public List<Store> stores() {
		return works.stores.stream().map(store -> new Store(at(store.c(), store.h(), store.s()), store.lot())).toList();
	}

	/** Where the stand for the book is. */
	public BlockPos stand() {
		return at(21, MachineFrame.over(MachineWings.LOW, 21, MachineWorks.LAY_S + 12), MachineWorks.LAY_S + 12);
	}

	/** Whether a block is part of the camera by the rail. */
	public boolean camera(BlockPos at) {
		return at.closerThan(at(MachineWorks.CAMERA[0], MachineWorks.CAMERA[1] + 1, MachineWorks.CAMERA[2]), 3.6);
	}

	/** Where the middle of a propeller is, on its right for 0 and on its left for 1, in its own measure. */
	public static double[] propeller(int which) {
		return new double[] {MachineWorks.DISC + 0.5, MachineWorks.HUB_H, (which == 0 ? -1 : 1) * MachineWorks.HUB_S + 0.5};
	}

	/** How many blocks it is. */
	public int blocks() {
		return board.count();
	}
}
