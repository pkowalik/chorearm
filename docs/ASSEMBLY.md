# Assembly

Allow a relaxed weekend, not counting printing.

> **Status:** nobody has built one yet. These steps come from the 3D model. If something doesn't fit, please open an issue.

> **Safety:** unplug the power before you touch a wire. The arm folds or drops whenever it has no power, so hold it up while you work. Do [setup steps 1 to 3](SETUP.md) first, because each motor needs its number before it goes in.

![From the side](images/side.png)

**Tools:** 3D printer, Soldering iron, Multimeter, L-shaped 2 and 2.5 mm hex keys, 2 mm hex driver with a shaft at least 90 mm long, 7 and 13 mm wrenches, Long-nose pliers, Small Phillips screwdriver, Wire strippers and cutters, Scissors, Hacksaw, Calipers, Safety glasses.

## Before you start

1. **Measure a servo first**
   - Do this before you print.
   - Case: 45.2 × 24.7 × 35 mm.
   - The shaft should sit 12.35 mm from the near end, and the four holes in the metal horn on a 14 mm circle. Those two and the horn's 2.5 mm thickness are guesses in this design. If yours differ, the STEP files need changing before you print.

2. **Measure your slicer's chute**
   - Unplug the slicer.
   - Measure from the top of the chute down to the cutter, and the width of the opening.
   - The food pusher reaches 45 mm below its stop plate and is 36 mm wide. Make it at least 15 mm shorter than the way down to the cutter, and narrower than the chute. The 90 × 73 mm plate must be wider than the opening on both sides, since it's what stops the pusher.
   - Use only a slicer that has a guarded chute.

## Put it together

3. **Number the servos on the bench**
   - Do this before anything is built, with one servo plugged in at a time.
   - Set the servo board's jumpers for USB, then connect the 12 V supply and the computer.
   - Run lerobot-setup-motors as the setup guide shows. It starts with the gripper, which is number 6, and ends with the turntable, number 1.
   - Write each number on its servo. Then unplug the 12 V supply.

4. **Put a metal horn on each shaft**
   - Each servo comes with two horns. Push one on the driven shaft and fix it with its center screw and a little threadlocker.
   - The horn on the back turns freely.
   - The turntable servo and the wrist roll servo need only the driven one. Leave their back horns off.

5. **Fit the board, jack and fuse holder**
   - Stick the servo board down between the four corner marks, with its USB socket toward the back slot.
   - Push the power jack in from outside and tighten its nut.
   - Tape the fuse holder to the floor. Leave the fuse out for now.

6. **Drop in the turntable servo**
   - This is servo number 1.
   - Plug two servo cables into it first. Then lower it into its cradle, shaft up, with both cables coming out of the notch.

7. **Make up the stop button**
   - The picture shows the button in the lid, but there the arm swings close above it. Don't put it there.
   - Use a boxed, twist-to-release emergency stop on about 1 m of two-core 18 AWG cable. Bring the cable out of the lid's 16 mm hole through an M16 cable gland.
   - Wire it to the button's normally closed contact, and solder half of the 2-pin plug to the other end. Check with a meter that the wires connect when the button is up and don't when it's pressed.

8. **Wire the power through the button**
   - Use 16 or 18 AWG wire, and cover each joint with heat-shrink tube.
   - Jack + goes to the fuse holder, then to the stop button's plug.
   - The plug's other wire goes to + on the servo board. Jack − goes straight to − on the board.
   - No other wire may feed the board's +. Never bridge the button's plug.

9. **Check the power before you go on**
   - Unplug the servo cable from the board.
   - Fit the 5 A fuse, join the button's plug and connect the 12 V supply.
   - The board should read 11.4 to 12.6 V, with + where it's marked. Press the red button: it should fall to 0 V, and stay there until you twist it.
   - If either is wrong, unplug it and find out why. Then unplug the supply.

10. **Fasten the bearing in the lid**
   - Press the bearing in flat, by its outer ring, until it sits on the ledge. If it's tight, sand the seat. If it's loose, add a smear of epoxy on the outside only.
   - Screw the bearing ring over it with six M3 × 10 flat screws. It's meant to keep the bearing from lifting out, so don't leave it off.
   - Check that the bearing still turns.

11. **Fit the turntable**
   - Push the turntable down through the bearing until its rim rests on the inner ring.
   - Turn the lid over. Screw the small turntable ring onto the turntable from below with four M3 × 8 flat screws. Its rim hooks under the bearing, and is meant to stop the arm from tipping out of the base.
   - The turntable should turn freely, with no up and down play.

12. **Close the base**
   - Plug one of the turntable servo's cables into the board. Bring the other one up through the round hole behind the turntable.
   - Join the button's plug, and check that no wire is pinched or near the horn.
   - Lower the lid with its turntable, and use six M3 × 12 flat screws.
   - Turn the turntable until its four holes line up with the servo's horn. Reach down through the empty servo frame with the long 2 mm driver, and put in four M3 × 6 button screws with a little threadlocker.
   - To open the base later, take out these ten screws.

13. **Slide in the shoulder servo**
   - This is servo number 2.
   - Plug in the cable that comes up out of the base, and a second one.
   - Slide the servo in from the open side until it meets the stop. Screw the cheek over it with two M3 × 8 flat screws.
   - Leave a loose loop in the cable from the base. The turntable swings 110° each way.

14. **Build the upper arm**
   - This is servo number 3.
   - Plug two cables into the servo and feed them through the small slot into the core's window. Slide the servo in.
   - Put a side plate on each side. Press three M3 nuts into the pockets, then add three M3 × 45 screws from the other side.
   - Tighten until the plates sit flat, and no more. If a nut spins, hold it with long-nose pliers.

15. **Join the upper arm to the shoulder**
   - Join the shoulder servo's loose cable to the elbow servo.
   - Slide the two round ends down over the shoulder's horns, and turn them until the holes line up.
   - Four M3 × 6 button screws go in each side, with a little threadlocker. Start all eight before you tighten any.

16. **Build the forearm**
   - It's the same as the upper arm, but turned over: the screws go in from the other side.
   - This is servo number 4. Two cables again, through the slot.

17. **Join the forearm to the elbow**
   - Join the elbow servo's loose cable to the forearm's servo.
   - Slide the round ends over the elbow's horns, and add four M3 × 6 button screws on each side.
   - Hold the arm up. With no power it folds under its own weight.

18. **Build the wrist**
   - This is servo number 5.
   - Plug in two cables and feed them out of the back of the wrist core first. Slide the servo in with its shaft facing out.
   - Screw the cap over it with four M3 × 10 flat screws.
   - Add the two side plates, two nuts and two M3 × 45 screws.

19. **Join the wrist to the forearm**
   - Join the forearm servo's loose cable to the wrist's servo.
   - Slide the round ends over the horns, and add four M3 × 6 button screws on each side.

20. **Fit the gripper hub**
   - Put a little silicone grease on the wrist cap's round collar.
   - Push the hub on, line up its four holes with the horn, and add four M3 × 6 button screws.
   - It should turn by hand without scraping. If it binds, sand the collar lightly.

21. **Fit the gripper servo**
   - This is servo number 6. It needs only one cable, which comes out beside its long end.
   - Slide the servo into the gripper body.
   - Put a cover on each side, then two nuts and two M3 × 45 screws.
   - Add the two horns.

22. **Build the moving finger**
   - Put the finger between its two side plates, with two nuts and two M3 × 45 screws.
   - Slide the round ends over the gripper servo's horns, and add four M3 × 6 button screws on each side.
   - Swing it by hand. It should close on the fixed finger and open wide without rubbing.

23. **Join the gripper to the hub**
   - Slide four M3 nuts into the slots at the sides of the gripper body.
   - Hold the gripper on the hub, and put four M3 × 12 flat screws in from behind, two on each side of the wrist.
   - Plug the gripper's cable into the wrist servo. Leave a loop big enough for the gripper to roll 160° each way.

24. **Stretch on the finger covers**
   - Trim two silicone covers to about 17 mm, and pull one over each finger tip.
   - Keep a clean pair for food and another for cleaning. Never swap them.

25. **Fit the wrist camera**
   - Screw the camera to its arm with four M2 × 6 screws, lens toward the finger tips.
   - Screw the arm to the gripper with two M3 × 10 screws. They bite into plastic, so stop when they're snug.

26. **Run the cables along the arm**
   - Every servo passes the signal to the next: board, turntable, shoulder, elbow, forearm, wrist, gripper.
   - Tie the cables to the arm's windows, not across a joint. Move every joint by hand to both ends. No cable may pull tight or get caught between two parts.
   - The wrist camera's own USB cable goes the same way.

27. **Bolt two clamps to the base**
   - Drop an M8 nut into the pocket inside each clamp. Push four M4 nuts up into the six-sided pockets under the base's ledge.
   - Slide the clamps over the ledge from behind. Put two M4 × 16 screws down through the top of each, and tighten them from above.

28. **Add the clamp bolts**
   - Push an M8 bolt through each knob from below, with a little epoxy around the bolt's head. Let it harden.
   - Screw each bolt up through its nut, and press a soft pad on the tip.
   - Make up the third knob and bolt too. It's for the camera pole.

29. **Clamp the arm to the counter**
   - The counter must be firm and flat, 20 to 50 mm thick, and not glass.
   - The back of the base goes at the counter's edge, so that the arm reaches over the counter.
   - Turn both knobs hand-tight, then try hard to lift and tip the base. It mustn't move. Try it again before every job, since printed clamps can creep loose.
   - For a shower or a floor, screw the base to a wide, heavy board instead, through the two holes in the ledge and with the clamps off.

30. **Put up the second camera**
   - Drop an M8 nut into the third clamp, and push two M4 nuts up into the pockets under its top jaw. Bolt the mast foot on from above with two M4 × 20 screws. Then add the clamp's bolt and pad.
   - Stand the tube in the foot and put the camera head on top. An M4 × 12 screw in the back of each grips the tube.
   - Fix the camera with four M2 × 6 screws.
   - Clamp the pole beside the arm, out of its reach, and turn the head until the camera sees the whole work area.

31. **Finish the food tools**
   - These are green. They must never touch a cleaner.
   - Push the rubber cap onto the button poker. Never use it to switch on anything with blades or heat.
   - Pick a slicer with a narrow, deep chute that the fingers don't fit into.
   - The food pusher's end points down when the hand tips 30° down. It suits a chute whose rim is 100 to 160 mm above the counter and 180 to 240 mm in front of the turntable's center.
   - Tape or screw both stands to the counter, pointing straight away from the turntable, with each grip block's middle 320 mm from its center. The arm can pick up from 280 to 370 mm.
   - Lay each tool in its notches with the grip block toward the arm.
   - Wash the tools by hand after each use. Food hides in the layers of a print, so replace them when they're scratched or stained.

32. **Finish the cleaning tools**
   - These are red. They must never touch food.
   - Stick hook tape on the pad holder and press on a scrub pad. The pad is tilted, so the hand tips 60° down to scrub something flat, and 30° up for a wall.
   - Cut a brush's handle to about 180 mm, lay it in the brush holder and tighten two hose clamps around it.
   - Use a separate brush for the toilet. Keep the red tools and stands well away from the green ones.

33. **Switch it on for the first time**
   - Clear the counter. Keep faces, hands, children and pets out of reach of the arm.
   - Plug the supply into a GFCI outlet, away from water.
   - Keep the button's box beyond the arm's reach, about 70 cm, and near your hand.
   - Hold the arm up, switch on, and press the red button. The servos should go limp and the arm should drop into your hand. It always falls when it's stopped, so keep a folded towel under it.
   - Then calibrate it as the setup guide shows, and make its first moves with nothing in the gripper, at low speed.

34. **Cover it for wet jobs**
   - The servos and the base aren't waterproof. Pull the sleeve over the arm and down over the whole base, and tie it below the lid. Leave the fingers free.
   - Stand the base on a block, off the floor, and let both cables hang in a loop so that drips run off. If the base gets wet, unplug it and stop.
   - Keep the supply and the computer outside a wet room, and bring in only a 12 V extension cable. Never take a mains extension cord in.
   - Unplug the arm before you spread or pour a cleaner. Leave the room, then plug it in from outside.
   - Use one cleaner at a time and never mix them. Never put bleach near an acid, ammonia or another cleaner.
   - Open a window, and wear gloves and eye protection.
