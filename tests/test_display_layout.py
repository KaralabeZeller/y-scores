import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from live_scoreboard import Feed, Renderer, display_color
from live_state import project, timeout_details
from manual_match import ManualMatch, SETTINGS
from tests import test_live_state


class DisplayLayoutTests(unittest.TestCase):
    def setUp(self):
        fixture=test_live_state.ProjectionTests();fixture.setUp()
        self.snapshot=fixture.snapshot
        self.snapshot['revision']=5
        self.snapshot['state'].update(status='PAUSED',clockRunning=False)
        self.event=dict(id='timeout',revision=5,type='TEAM_TIMEOUT_RECORDED',period=1,
                        effectiveElapsedMs=1860000,recordedAt='2026-09-29T12:00:00Z',teamSide='TEAM_A')
        self.view=project(self.snapshot)
        self.view.update(timeout_seconds=42,timeout_team=1)
        for team,color in zip(self.view['teams'],[(0,0,0),(40,125,255)]):team['color']=color
        self.renderer=Renderer(Path(__file__).resolve().parents[1]/'fonts')

    def test_long_team_name_moves_one_pixel_without_touching_other_panels(self):
        self.view['teams'][0]['name']='A VERY LONG TEAM NAME'
        with patch('live_scoreboard.time.monotonic',return_value=100):
            initial=self.renderer.render(self.view)
        with patch('live_scoreboard.time.monotonic',return_value=100.5):
            paused=self.renderer.render(self.view)
        self.assertEqual(initial.tobytes(),paused.tobytes())
        with patch('live_scoreboard.time.monotonic',return_value=101.09):
            moved=self.renderer.render(self.view)
        self.assertEqual(initial.crop((1,0,64,9)).tobytes(),moved.crop((0,0,63,9)).tobytes())
        self.assertNotEqual(initial.crop((0,0,64,9)).tobytes(),moved.crop((0,0,64,9)).tobytes())
        self.assertEqual(initial.crop((64,0,192,64)).tobytes(),moved.crop((64,0,192,64)).tobytes())
        self.assertEqual(initial.crop((0,9,64,64)).tobytes(),moved.crop((0,9,64,64)).tobytes())

    def test_new_team_name_restarts_scroll_at_beginning(self):
        self.view['teams'][0]['name']='A VERY LONG TEAM NAME'
        with patch('live_scoreboard.time.monotonic',return_value=100):
            self.renderer.render(self.view)
        self.view['teams'][0]['name']='ANOTHER LONG TEAM NAME'
        with patch('live_scoreboard.time.monotonic',return_value=120):
            changed=self.renderer.render(self.view)
            fresh=Renderer(Path(__file__).resolve().parents[1]/'fonts').render(self.view)
        self.assertEqual(changed.tobytes(),fresh.tobytes())

    def test_requester_and_countdown_follow_same_effective_event(self):
        self.assertEqual(timeout_details(self.snapshot,[self.event]),dict(seconds=50,team=0))
        self.snapshot['revision']=7
        replacement=self.event | dict(id='replacement',revision=7,teamSide='TEAM_B',recordedAt='2026-09-29T12:00:05Z')
        correction=dict(id='correction',revision=6,type='EVENT_REPLACED',targetEventId='timeout')
        self.assertEqual(timeout_details(self.snapshot,[self.event,correction,replacement]),dict(seconds=55,team=1))
        self.assertIsNone(timeout_details(self.snapshot,[self.event,correction]))

    def test_unknown_team_does_not_guess_requester(self):
        for side in (None,'UNKNOWN'):
            self.assertEqual(timeout_details(self.snapshot,[self.event | dict(teamSide=side)]),dict(seconds=50,team=None))
        self.view['timeout_team']=None
        frame=self.renderer.render(self.view)
        self.assertIn((255,255,0),[colour for _,colour in frame.crop((64,44,128,59)).getcolors()])

    def test_timeout_owner_is_published_only_with_complete_event_history(self):
        feed=Feed('https://example.invalid','7ccdc25d-c50e-49a1-be46-cba1cf9d482d')
        self.addCleanup(feed.connection.close)
        feed.snapshot=self.snapshot;feed.events=[self.event];feed.events_revision=5;feed.received=100
        with patch('live_scoreboard.time.monotonic',return_value=100):
            view=feed.view()
            self.assertEqual((view['timeout_team'],view['timeout_seconds']),(0,50))
            feed.events_revision=4
            view=feed.view()
            self.assertIsNone(view['timeout_team'])
            self.assertIsNone(view['timeout_seconds'])

    def test_plain_timeout_digits_use_requesting_team_colour(self):
        before=copy.deepcopy(self.view)
        frame=self.renderer.render(self.view)
        colours={colour for _,colour in frame.crop((64,44,128,59)).getcolors()}
        self.assertIn((40,125,255),colours)
        self.assertNotIn((235,235,235),colours)
        self.assertEqual(self.view,before)
        self.view['timeout_team']=0
        frame=self.renderer.render(self.view)
        self.assertIn((235,235,235),[colour for _,colour in frame.crop((64,44,128,59)).getcolors()])

    def test_saturated_team_colours_do_not_get_white_contrast_assistance(self):
        for color in ((255,0,0),(0,0,255),(0,255,0),(60,0,0)):
            with self.subTest(color=color):
                self.view['teams'][0].update(color=color,timeouts=1)
                self.view['timeout_team']=0
                frame=self.renderer.render(self.view)
                for region in ((0,0,64,39),(64,44,128,59)):
                    colours={colour for _,colour in frame.crop(region).getcolors()}
                    self.assertIn(display_color(color),colours)
                    self.assertNotIn((235,235,235),colours)

    def test_deep_blue_is_lifted_without_mutating_team_colour(self):
        for color in ((13,0,255),(8,0,255)):
            adjusted=display_color(color)
            self.assertEqual(adjusted[2],255)
            self.assertGreater(adjusted[0],adjusted[1])
            self.assertGreater(adjusted[1],80)
            self.assertGreaterEqual(sum(c*w for c,w in zip(adjusted,(.2126,.7152,.0722))),109.5)
            self.view['teams'][0].update(color=color,timeouts=1)
            self.view['timeout_team']=0
            frame=self.renderer.render(self.view)
            for region in ((0,0,64,9),(0,10,64,36),(64,44,128,59)):
                self.assertIn(adjusted,{c for _,c in frame.crop(region).getcolors()})
            self.assertEqual(self.view['teams'][0]['color'],color)
        self.assertEqual(display_color((0,255,0)),(0,255,0))
        self.assertEqual(display_color((40,125,255)),(40,125,255))

    def test_near_black_scores_keep_readable_white_outline(self):
        self.view['teams'][0]['color']=(59,59,59)
        frame=self.renderer.render(self.view)
        colours={colour for _,colour in frame.crop((0,10,64,36)).getcolors()}
        self.assertIn((59,59,59),colours)
        self.assertIn((235,235,235),colours)

    def test_swap_moves_complete_team_panels_without_changing_clock_or_owner(self):
        self.view['teams'][0].update(score=12,timeouts=1,penalties=[(7,93)])
        self.view['teams'][1].update(score=25,timeouts=2,penalties=[(19,42)])
        before=copy.deepcopy(self.view)
        with patch('live_scoreboard.time.monotonic',return_value=100):
            normal=self.renderer.render(self.view)
            swapped=self.renderer.render(self.view,swap_teams=True)
        self.assertEqual(normal.crop((0,0,64,64)).tobytes(),swapped.crop((128,0,192,64)).tobytes())
        self.assertEqual(normal.crop((128,0,192,64)).tobytes(),swapped.crop((0,0,64,64)).tobytes())
        self.assertEqual(normal.crop((64,0,128,64)).tobytes(),swapped.crop((64,0,128,64)).tobytes())
        self.assertEqual(self.view,before)

    def test_match_swap_composes_with_saved_physical_orientation(self):
        with patch('live_scoreboard.time.monotonic',return_value=100):
            for device_swapped in (False, True):
                with self.subTest(device_swapped=device_swapped):
                    self.view['sides_swapped'] = False
                    original = self.renderer.render(self.view,swap_teams=device_swapped)
                    self.view['sides_swapped'] = True
                    swapped = self.renderer.render(self.view,swap_teams=device_swapped)
                    self.assertEqual(original.crop((0,0,64,64)).tobytes(),swapped.crop((128,0,192,64)).tobytes())
                    self.assertEqual(original.crop((128,0,192,64)).tobytes(),swapped.crop((0,0,64,64)).tobytes())
                    self.assertEqual(original.crop((64,0,128,64)).tobytes(),swapped.crop((64,0,128,64)).tobytes())
                    self.view['sides_swapped'] = False
                    self.assertEqual(self.renderer.render(self.view,swap_teams=device_swapped).tobytes(),original.tobytes())

    def test_offline_overrides_timeout_and_no_regular_period_text(self):
        self.view['status']='OFFLINE'
        with patch.object(self.renderer,'tile',wraps=self.renderer.tile) as tile:
            self.renderer.render(self.view)
        labels=[str(call.args[0]) for call in tile.call_args_list]
        self.assertIn('OFFLINE',labels)
        for absent in ('42','TO 42s','P1'):self.assertNotIn(absent,labels)

    def test_period_markers_fit_one_to_ten_periods(self):
        for count in range(1,11):
            with self.subTest(count=count):
                self.view.update(period_count=count,period=count)
                frame=self.renderer.render(self.view)
                blocks=[];last=(0,0,0)
                for x in range(64,128):
                    colour=frame.getpixel((x,4))
                    if colour!=(0,0,0) and last==(0,0,0):blocks.append(colour)
                    last=colour
                self.assertEqual(len(blocks),count)
                self.assertEqual(blocks[-1],(235,235,235))
                self.assertEqual(blocks.count((235,235,235)),1)
                self.assertEqual(frame.getpixel((64,4)),(0,0,0))
                self.assertEqual(frame.getpixel((127,4)),(0,0,0))
                self.assertIsNone(frame.crop((64,5,128,14)).getbbox())

    def test_overtime_and_large_count_use_readable_labels(self):
        for period,count,label in [(3,2,'OT1'),(11,12,'P11')]:
            self.view.update(period=period,period_count=count)
            with patch.object(self.renderer,'tile',wraps=self.renderer.tile) as tile:self.renderer.render(self.view)
            self.assertIn(label,[str(call.args[0]) for call in tile.call_args_list])

    def test_live_clock_remains_period_relative(self):
        self.snapshot['configuration']['regularPeriodCount']=4
        self.snapshot['state'].update(currentPeriod=2,periodElapsedAnchorMs=0)
        view=project(self.snapshot)
        self.assertEqual((view['period_count'],view['period'],view['elapsed_seconds']),(4,2,0))

    def test_manual_configuration_and_owner_without_changing_clock_rules(self):
        with tempfile.TemporaryDirectory() as directory:
            match=ManualMatch(Path(directory)/'manual.json',lambda:100.)
            def command(action,**extra):return match.command(dict(action=action,revision=match.snapshot()['revision'],**extra))
            command('setup',settings=SETTINGS | dict(periods=10))
            command('timeout',team=1)
            view=match.view()
            self.assertEqual((view['period_count'],view['timeout_team'],view['timeout_seconds']),(10,1,60))
            command('endTimeout')
            self.assertIsNone(match.view()['timeout_team'])
            command('nextPeriod')
            self.assertEqual(match.view()['elapsed_seconds'],0)
