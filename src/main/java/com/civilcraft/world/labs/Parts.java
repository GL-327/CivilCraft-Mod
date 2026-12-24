package com.civilcraft.world.labs;

import java.util.ArrayList;
import java.util.List;

/**
 * The steps of rebuilding a doorway by hand and the part each one takes. The ring goes back first and the leaves only fit a whole
 * ring. Coolant, cable and the generator can go in at any time. It starts up from the desk once everything is in.
 */
public final class Parts {
	public static final String SEGMENT = "ring_segment";
	public static final String LEAF = "aperture_leaf";
	public static final String COOLANT = "coolant_line";
	public static final String CABLE = "ring_cable";
	public static final String GENERATOR = "ring_generator";
	public static final String DESK = "computer_desk";
	/** Cells of coolant line one Coolant Line lays. */
	public static final int COOLANT_PER = 4;
	/** Cells of cable one Ring Cable lays. */
	public static final int CABLE_PER = 3;

	public enum Step {
		RING(Parts.SEGMENT, "Fit the ring segments"),
		COOLANT(Parts.COOLANT, "Lay the coolant line"),
		LEAVES(Parts.LEAF, "Fit the aperture leaves"),
		CABLE(Parts.CABLE, "Run cable from the desk"),
		POWER(Parts.GENERATOR, "Fit a generator on its bed"),
		START(null, "Start it up from the desk");

		public final String part;
		public final String text;

		Step(String part, String text) {
			this.part = part;
			this.text = text;
		}
	}

	/** How far a doorway has got: what is still to put in, whether it has power, whether it has been started and whether a desk stands by it. */
	public record Progress(int segmentsLeft, int coolantLeft, int leavesLeft, int cableLeft, boolean powered, boolean started, boolean desk) {
		public boolean built() {
			return segmentsLeft == 0 && coolantLeft == 0 && leavesLeft == 0 && cableLeft == 0 && powered;
		}
	}

	private Parts() {
	}

	/** The steps that can be worked on now, in the order they are shown. */
	public static List<Step> open(Progress p) {
		List<Step> steps = new ArrayList<>();
		if (p.segmentsLeft() > 0) {
			steps.add(Step.RING);
		}
		if (p.coolantLeft() > 0) {
			steps.add(Step.COOLANT);
		}
		if (p.leavesLeft() > 0 && p.segmentsLeft() == 0) {
			steps.add(Step.LEAVES);
		}
		if (p.cableLeft() > 0) {
			steps.add(Step.CABLE);
		}
		if (!p.powered()) {
			steps.add(Step.POWER);
		}
		if (p.built() && !p.started() && p.desk()) {
			steps.add(Step.START);
		}
		return steps;
	}

	/** Whether a step is waiting on another first, and which. Null when it can be done. */
	public static Step waitsOn(Step step, Progress p) {
		if (step == Step.LEAVES && p.segmentsLeft() > 0) {
			return Step.RING;
		}
		return null;
	}

	/** Whether it may be started: everything is in, it has not started yet and the desk is there. */
	public static boolean ready(Progress p) {
		return open(p).contains(Step.START);
	}

	/** Whether it runs: built, started and with its desk. A doorway whose desk has gone stays dark until one is bolted back. */
	public static boolean running(Progress p) {
		return p.built() && p.started() && p.desk();
	}

	/** How many of a part are still wanted for so many cells, when each lays {@code per}. */
	public static int items(int cellsLeft, int per) {
		return cellsLeft <= 0 ? 0 : (cellsLeft + per - 1) / per;
	}

	/** How many of a step's part are still wanted. */
	public static int wanted(Step step, Progress p) {
		return switch (step) {
			case RING -> p.segmentsLeft();
			case COOLANT -> items(p.coolantLeft(), COOLANT_PER);
			case LEAVES -> p.leavesLeft();
			case CABLE -> items(p.cableLeft(), CABLE_PER);
			case POWER -> p.powered() ? 0 : 1;
			case START -> 0;
		};
	}

	/** The step a held part is for, or null. */
	public static Step stepFor(String itemId) {
		for (Step step : Step.values()) {
			if (step.part != null && step.part.equals(itemId)) {
				return step;
			}
		}
		return null;
	}
}
