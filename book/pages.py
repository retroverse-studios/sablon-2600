"""The words of the book, page by page, except for the sixteen figures, which are in figures.txt.

Each page is (id, class, html). `@id@` in the text becomes the number of that page. The sums and the charts come from
draw.py, and the asserts stop the book if a sentence no longer fits them.
"""
from draw import (ANSWER, COUNT, FULL, GEORGE, GOOD, KEY, KEYS, LATIN, NAME, NELL, NELL_MARKS, SAYS, add, answer, dots, empty_chart,
                  figure, plus, shield, stack, svg, swapped, table, tally, turned)

fig = lambda n, wide=9: figure(KEY[n], wide)
the = lambda n: n if n.startswith("The ") else n
YOU = {"nell": plus(NELL[0], NELL[14]), "george": plus(GEORGE[0], GEORGE[14])}
names = lambda f: [NAME[k] for k in f]

# what the words below say
assert names(NELL[4:]) == ["Joy", "The Girl", "The Meeting", "Lesser Fortune", "The Dragon's Tail", "White", "Great Fortune", "Loss", "Lesser Fortune", "The Prison", "Gain"]
assert NAME[YOU["nell"]] == "Joy" and answer(NELL) == "Yes, with some work"
assert names(GEORGE) == ["Gain", "Loss", "Joy", "Great Fortune", "The Meeting", "Joy", "Gain", "The Prison", "The Road", "The Girl", "The Dragon's Tail", "Lesser Fortune", "Red", "White", "The Meeting"]
assert NAME[YOU["george"]] == "Great Fortune" and answer(GEORGE) == "It could go either way"
yes = sum(v for k, v in COUNT["answer"].items() if k.startswith("Yes"))
no = COUNT["answer"]["No. Sorry about that"] + COUNT["answer"]["Probably not"]
assert (round(yes / 655.36), round(no / 655.36), round((65536 - yes - no) / 655.36)) == (54, 28, 18)
assert names(NELL)[4] == "Joy"
assert [sum(GOOD[k] == g for k in KEYS) for g in (2, 0, 1)] == [7, 7, 2]
assert [sum(GOOD[k] == g for k in COUNT["judge"]) for g in (2, 0, 1)] == [3, 3, 2]
assert plus(KEY["Loss"], KEY["Great Fortune"]) == KEY["The Prison"] and GOOD[KEY["Loss"]] + GOOD[KEY["Great Fortune"]] == 2
assert plus(plus(KEY["Gain"], KEY["The Prison"]), KEY["Lesser Fortune"]) == "2222" and plus(GEORGE[6], GEORGE[7]) == KEY["Lesser Fortune"]
assert names(FULL[0])[:4] == ["The Meeting", "The Girl", "Great Fortune", "Sorrow"] and NAME[FULL[0][14]] == "Loss"

PLANETS = [("The Sun", "Great Fortune", "Lesser Fortune"), ("The Moon", "The Road", "The People"), ("Mercury", "White", "The Meeting"), ("Venus", "The Girl", "Loss"),
           ("Mars", "The Boy", "Red"), ("Jupiter", "Gain", "Joy"), ("Saturn", "The Prison", "Sorrow"), ("The dragon", "The Dragon's Head", "The Dragon's Tail")]
assert sorted(n for p in PLANETS for n in p[1:]) == sorted(NAME.values())


def sayings(place, note):
    return "".join(f'<li>{figure(k, 6.4)}<span><b>{NAME[k]}</b> {SAYS[place][k]}</span></li>' for k in KEYS if k in SAYS[place])


def rule():
    row = lambda j, label: f'<tr><th>{label}</th>' + "".join(f"<td>{ANSWER[j, w]}</td>" for w in ("BAD", "MIXED", "GOOD")) + "</tr>"
    return ('<table class="plain rule"><tr><th></th><th>Two bad ones</th><th>One of each, or in between</th><th>Two good ones</th></tr>'
            + row("GOOD", "A good Judge") + row("NEUTRAL", "Either way") + row("BAD", "A bad Judge") + "</table>")


def before(means):
    glance = "".join(f'<li>{figure(k, 7)}<span><a href="#w{k}"><b>{NAME[k]}</b></a> {means[k]}</span><i>@w{k}@</i></li>' for k in KEYS)
    lines = "".join("<tr><td></td><td></td></tr>" for _ in range(4))
    return [
        ("cover", "cover", ""),
        ("mine", "mine", '<div><h2>This book belongs to</h2><p class="line"></p><h2>who would like to know</h2><p class="line"></p><p class="line"></p><p>The answer is somewhere after page @chart@.</p></div>'),
        ("contents", "contents", "<h2>What is in it</h2>@CONTENTS@"),
        ("start", "", f"""<h2>Two minutes</h2><p>This is a very old way to get an answer out of the ground. It is called <b>geomancy</b>, and all you need is a finger and some sand. A pencil and the back of an envelope will do.</p>
<ol><li>Think of something that you would like to know.</li><li>Tap a row of dots. Do not count them. Stop when you feel like it.</li><li>Do that three more times, so that you have four rows.</li><li>Now count. If a row has an odd number of dots, put down <b>one</b> dot. If the number is even, put down <b>two</b>.</li></ol>
<p>Here is somebody’s. The dots are crossed off in twos, which is quicker than counting. All that matters is whether there is one left over.</p>{tally([7, 5, 8, 9])}
<p>One, one, two, one. Four rows make a <b>figure</b>, and there are sixteen of them. This one is called {the("The Boy")}. Look yours up on the next page.</p>
<p>That is a reading already. The big one is made from four of these, and it takes about ten minutes.</p>"""),
        ("glance", "glance", f"<h2>What you got</h2><ul>{glance}</ul>"),
        ("work", "work", f'<h2>Room for six</h2><p>Tap in the wide space, and put your one or two at the side.</p><div class="six">' + "".join(f'<table class="blank">{lines}<tr class="n"><td colspan="2"></td></tr></table>' for _ in range(6)) + "</div>"),
        ("not", "", """<h2>What it will not do</h2><p>It will not tell you what is going to happen. There is no scientific evidence that dots in the sand know anything about you, or about next Thursday. The sums are real. What the figures mean is a tradition, and people made it up, and went on making it up.</p>
<p>So do not use this book to choose a doctor, a house or a husband. Do not use it to get rid of one either.</p>
<h3>What it is good for</h3><ul><li>It makes you say what the question is. That is often most of the work.</li><li>It gives you an answer that you did not choose, and then you find out what you think of it. If it says no and your heart sinks, you have learnt something. If it says no and you feel better, you have learnt more.</li><li>The adding up is lovely. It is the same adding up that a computer does, and people were doing it in the sand eight hundred years ago.</li></ul>
<h3>If somebody is really worried</h3><p>Brush the sand flat. Ask how they are, and listen. If it is serious, help them to find a person whose job it is.</p>"""),
        ("ask", "", """<h2>What to ask</h2><p class="part">Part one: poking the sand</p><p>The big reading gives you a yes or a no, or something in between. So ask it something that a yes or a no would answer.</p>
<table class="plain two"><tr><th>It can do this</th><th>It cannot do this</th></tr><tr><td>Shall I get a dog?</td><td>What sort of dog?</td></tr><tr><td>Will I like it there?</td><td>Where shall I go?</td></tr><tr><td>Is it worth mending?</td><td>How do I get the back off?</td></tr></table>
<h3>One thing at a time</h3><p>"Shall I go, or stay and paint the kitchen?" is two questions. If it says yes, you are no further on.</p>
<h3>Say it out loud</h3><p>Or write it down, before you start. A question that you have not quite said will change its shape afterwards, to fit the answer.</p>
<h3>Not a trick question</h3><p>You can ask it whether Paris is in France. Nearly half the time it will say no, or it will not say. You will have proved something, but it is not a nice way to spend an evening.</p>
<h3>Not somebody else’s business</h3><p>"Does she still like him?" is not yours to ask. "Shall I ring her?" is.</p>"""),
        ("count", "", """<h2>Why you must not count</h2><p>Because then it would be your answer, and you had that one already.</p>
<p>It is harder than it sounds. Tap five times with a finger, and some part of you has said <i>five</i>. So go quickly, or think about the question, or look at the sea. Talk to somebody. Stop when you stop.</p>
<h3>How many?</h3><p>Anything will do. Fewer than four, and you cannot help knowing. More than twenty, and it is a hobby. Most people come out at between six and twelve.</p>
<h3>Right to left</h3><p>The old way is to begin each row at the right and go towards the left, and to put the first figure at the right as well. Arabic is written that way, and the habit came along with the method. It is not a rule. The sums come out the same, as long as you keep to one direction.</p>
<h3>Are you as good as a coin?</h3><p>Probably not. A coin has no idea what it did last time, and you have. If you would like it to be perfectly fair, toss a coin for each row: heads is one and tails is two. It is not nearly so nice.</p>"""),
        ("rows", "", f"""<h2>Four rows</h2><p>Every figure is read from the top down, and each row has a name.</p>
<table class="plain rows4"><tr><th style="color:#c83c3c">Fire</th><td>What you want. Getting up and doing it.</td></tr><tr><th style="color:#a37c08">Air</th><td>What you think, and what you say.</td></tr><tr><th style="color:#3f7fd0">Water</th><td>What you feel, and who for.</td></tr><tr><th style="color:#4f9a35">Earth</th><td>What there is. Money, bricks and dinner.</td></tr></table>
<p>One dot is <b>awake</b>. Two dots are <b>resting</b>. So The Boy, who is awake in fire, air and earth, wants it, says so, and picks it up. What he has not got is any feeling for how it will go down.</p>
<div class="line4">{fig("The Boy")}{fig("The Girl")}{fig("Joy")}{fig("Sorrow")}</div>
<p>The Girl is awake in fire, water and earth. She has not told you what she thinks. Joy has nothing but fire, and it goes straight up. Sorrow has nothing but earth.</p>
<h3>You can do this with any of them</h3><p>If you forget what a figure means, look at which rows are awake, and make something up. That is roughly how it was done in the first place.</p>
<p>The four names are old. What we have put beside them is ours, and so are the colours.</p>"""),
        ("families", "", f"""<h2>Upside down, and inside out</h2><p>You do not need to learn sixteen things. Most of them come in twos.</p>
<h3>Upside down</h3><p>Stand on the other side of the sand, and your figure is a different one. It nearly always means the other half of the same thought.</p>
<div class="couples">{"".join(f'<span>{figure(a, 7)}{figure(turned(a), 7)}<small>{NAME[a]}, {NAME[turned(a)]}</small></span>' for a in ("2211", "2121", "1222", "1211", "2212", "2111"))}</div>
<p>Four of them do not care which way up you are: The Road, The People, The Prison and The Meeting.</p>
<h3>Inside out</h3><p>Change every one to a two, and every two to a one. The Road turns into The People. The Prison turns into The Meeting, which is one way of getting out.</p>
<h3>Two each</h3><p>The old books gave two figures to each of the planets that they knew.</p>
<table class="plain planets">{"".join(f"<tr><th>{p}</th><td>{a}</td><td>{b}</td></tr>" for p, a, b in PLANETS)}</table>"""),
        ("read", "", """<h2>How to read a figure</h2><p>The next part has two pages for each. On the left is the figure, in the sand. On the right is what it is supposed to mean.</p>
<h3>The light</h3><p>Seven of the sixteen are counted as good, and they are done at <b>dawn</b>. Seven are bad, and they are done at <b>dusk</b>. Two of them could go either way, so they are out by <b>moonlight</b>.</p>
<h3>Good and bad</h3><p>Good means that you will probably be pleased to see it. It does not mean that it is good for everything. The Prison is a bad figure, and it is just what you want if you asked whether the rabbit hutch would hold. So each has two lists: what it is good for, and what it is not.</p>
<h3>The tracks</h3><p>Somebody was there before you. A <b>jerboa</b> is a small desert animal with very long back legs. It hops, and it comes out at night. Ours belongs to the Atari cartridge, where she will poke the sand for you if you ask. Look at what she did, and you may not need the words.</p>
<p>No old book that we know of has a jerboa in it.</p>"""),
        ("sixteen", "sixteen", f"""<div><h2>The figures</h2><p class="part">Part two</p><p>Sixteen, because there are four rows and two ways to do each: 2 × 2 × 2 × 2.</p>
<p>The names are translated from the Latin ones, which are there as well, in case you meet somebody who uses them.</p></div>"""),
    ]


def after():
    n, g = NELL, GEORGE
    judge = "".join(f'<li>{figure(k, 6.4)}<span><b>{NAME[k]}</b> {SAYS["JUDGE"][k]} <i>{t}</i></span></li>' for k, t in (
        (KEY["Great Fortune"], "The best Judge there is. It will take as long as it takes."),
        (KEY["Gain"], "Yes, and then it is yours to look after."),
        (KEY["Lesser Fortune"], "Yes, if you do it now, and not by yourself."),
        (KEY["The People"], "What the Witnesses say goes. The Judge is only repeating it."),
        (KEY["The Meeting"], "Somebody else has a say in this. Go and hear it."),
        (KEY["The Road"], "Something will change. If that is what you asked for, good."),
        (KEY["The Prison"], "Not now. Ask yourself who has the key."),
        (KEY["Loss"], "You will be without it. You may find that you like the room."),
    ))
    ends = f"{SAYS['YOU'][YOU['nell']]}"
    return [
        ("chart", "", f"""<h2>The big one</h2><p class="part">Part three: the chart</p>{shield(n)}
<p>This is a whole reading. You make the four figures at the <b>top right</b>, and that is the end of the poking. All the others are worked out from those. They come down two by two, until there is one left at the bottom, and it is called the <b>Judge</b>.</p>
<p>It belongs to Nell Archer, who will be helping us for the rest of the book. She has asked: <i>Shall I get a dog?</i></p>
<p>The next pages do it a step at a time. If you want to do your own as we go, there is an empty one on page @mychart@, with lines for the marks before it.</p>
<h3>What they are called</h3><p>The first four are the <b>Mothers</b>, and the next four are the <b>Daughters</b>. The four in the second row are often called the <b>Nieces</b>. The two above the Judge are the <b>Witnesses</b>. So it is a family, in a court. You may know one like it.</p>"""),
        ("mothers", "", f"""<h2>First, sixteen rows</h2><p>Nell sat on the back step, with a stick. She poked sixteen rows of dots and thought about dogs. These are the first four, and they are the ones on page @start@.</p>{tally(NELL_MARKS[:4])}
<p>So her first figure is <b>The Boy</b>. It goes at the top right of the chart. The first figure stands for whoever is asking, and she did not think that was funny.</p>
<p>Here is all of it.</p>
<table class="plain marks"><tr><th>Rows</th><th>Dots in each</th><th>Odd or even</th><th></th><th>Figure</th></tr>{"".join(f'<tr><td>{4 * i + 1} to {4 * i + 4}</td><td>{", ".join(map(str, NELL_MARKS[4 * i:4 * i + 4]))}</td><td>{", ".join("odd" if c == "1" else "even" for c in n[i])}</td><td>{figure(n[i], 6)}</td><td>{NAME[n[i]]}</td></tr>' for i in range(4))}</table>
<p>That is all that the sand has to say. You could go in now and do the rest at the kitchen table.</p>
<h3>Only now do you count</h3><p>Do all sixteen rows first. If you count as you go, you will begin to see what is coming, and your finger will want to help.</p>"""),
        ("daughters", "", f"""<h2>Then stack them</h2><p>The next four are made out of the first four, by going across instead of down.</p>
<p>Take the <b>top row</b> of each of the four. Put them one under another, with the first figure’s at the top. That is figure five.</p>{stack(n[:4])}
<p>One, two, two, two. It is <b>Joy</b>. Then do the same with the second rows, and that is figure six. The third rows make figure seven, and the bottom rows make figure eight.</p>{shield(n, 8)}
<h3>Nothing is turned round</h3><p>It is tempting to think that the figures have been laid on their sides. They have not. If you write the four Mothers as a square of ones and twos, the Mothers are what you read down it, and the Daughters are what you read across.</p>
<p>So the Daughters have exactly the same dots as the Mothers. They have only been dealt out in a different order.</p>"""),
        ("nieces", "", f"""<h2>Then add them up</h2><p>Take two figures that are side by side. Look at their top rows, and count the dots in both. If there are three, that is odd, and you put down one. If there are two or four, that is even, and you put down two. Do the same for the other rows.</p>{add(n[0], n[1])}
<p>So The Boy and Great Fortune make <b>The Dragon’s Tail</b>. It goes underneath, between them.</p>
<h3>The quick way</h3><p>If the two rows are the <b>same</b>, put down <b>two</b>. If they are <b>different</b>, put down <b>one</b>. You will find yourself doing it like that after about five minutes.</p>
<p>Eight figures make four.</p>{shield(n, 12)}
<h3>If you hate adding</h3><p>There is a table of every pair on page @adding@. Nobody will know.</p>"""),
        ("court", "", f"""<h2>Then two, and then one</h2><p>Add the four in pairs, in the same way, and there are two. They are the <b>Witnesses</b>. Add those, and you have the <b>Judge</b>.</p>
<div class="sums">{add(n[12], n[13], 100)}</div>
<p>Lesser Fortune and The Prison make <b>Gain</b>. That is what the sand has to say about the dog.</p>
<h3>One more</h3><p>Now go back to the very first figure, the one that stands for you, and add it to the Judge. The Boy and Gain make <b>Joy</b>. It is not drawn on the chart. We call it <b>You</b>. The books call it the <b>Reconciler</b>, and some of them say to use it only when the Judge is not clear.</p>
<div class="sums">{add(n[0], n[14], 100)}</div>
<h3>Why the first?</h3><p>Because it was the first thing that your own hand did. It is a custom, and not arithmetic. Some readers add a different one, picked for what the question is about.</p>"""),
        ("check", "", f"""<h2>The Judge is always even</h2><p>Count the dots in your Judge. There must be four, six or eight. If there are five or seven, you have made a mistake.</p>
<p>This is a gift. Old books used it, and so do the people who write programs, for much the same reason.</p>
<h3>Why it works</h3><p>The Mothers and the Daughters have the same dots, as we saw. So every dot has been counted twice by the time that you get to the Judge, once down and once across. Twice anything is even.</p>
<h3>What it finds</h3><p>It finds any <i>one</i> mistake in the adding up or the stacking, wherever it was. It does not say where. Two mistakes can hide each other. And it cannot tell if you got the first four wrong, because it was not there.</p>
<h3>So only eight can be the Judge</h3><div class="eight">{"".join(f"<span>{figure(k, 7)}<small>{NAME[k]}</small></span>" for k in KEYS if dots(k) % 2 == 0)}</div>
<p>If somebody tells you that their Judge was Joy, do not argue. Offer to look at their adding.</p>"""),
        ("judge", "", f"""<h2>Yes, no, and so on</h2><p>Look at the Judge first. If it is a good figure, that is a yes. If it is bad, that is a no. Then look at the two Witnesses, and see if they agree.</p>{rule()}
<p>The rule in the four corners is an old one. If the Judge is good and the Witnesses are not, you get it late, and with trouble. If the Judge is bad and the Witnesses are good, you get it, and it does not last. The five in the middle are ours.</p>
<h3>Nell’s dog</h3><p>Gain is a good Judge. One Witness is Lesser Fortune, and that is good. The other is The Prison, and that is not. So it is one of each: <b>{answer(n).lower()}</b>.</p>
<h3>It is an optimist</h3><p>We tried every chart there is. A little over half of them, 54 in 100, begin with a yes. Only 28 in 100 come to <i>no</i> or <i>probably not</i>. The other 18 will not say. So if you want to be told no, you may have to ask twice.</p>"""),
        ("witnesses", "", f"""<h2>Who the Witnesses are</h2><p>Two figures stand over the Judge, and people have not always agreed about what they are there for. Choose one of these ways before you start.</p>
<h3>Past and next</h3><p>The one on the right is what is <b>behind</b> the question. The one on the left is what is <b>in front</b> of it. This is what the Atari does, and it is the easier one to tell as a story.</p>
<h3>You and the other side</h3><p>The one on the right is <b>your side</b> of it. The one on the left is <b>theirs</b>, or its. Use this if there is somebody else in the question, or a dog.</p>
<h3>Nell tries both</h3><p>Behind her is Lesser Fortune. She had some help. When she was small there was a dog called Biscuit, and her dad did all the walking. In front is The Prison, a wait, or a wall. The dogs’ home has a list.</p>
<p>Now the other way. On her side is luck, and friends to help. On the dog’s side is a wall. She has not got a gate.</p>
<p>So she needs to ring the dogs’ home, and she needs a gate. The Judge says that she will get it, and then she will have to keep it. And then there is You, at the end: <i>{ends}</i></p>
<p>She has ordered the gate.</p>"""),
        ("houses", "", f"""<h2>The twelve houses</h2><p>You can leave this page out. It is for people who do not want to go to bed yet.</p>
<p>In the 1500s and after, readers took the first twelve figures, four, four and four, and put each of them in a <b>house</b>. The houses come from astrology. So the chart had something to say about your whole life, whatever it was that you had asked.</p>
<table class="plain houses">{"".join(f"<tr><td>{i + 1}</td><td>{a}</td><td>{i + 7}</td><td>{b}</td></tr>" for i, (a, b) in enumerate((("You, and your looks", "Husbands, wives, and open enemies"), ("Money, and things", "Wills, debts, and endings"), ("Brothers and sisters, letters", "Long journeys, and learning"), ("Home, and where you began", "Your work, and what people say"), ("Children, and fun", "Friends, and hopes"), ("Work, health, and servants", "Secrets, and what you do to yourself"))))}</table>
<h3>What Agrippa says you will get</h3><ul><li>The People in the first house: perhaps a mark near your left eye.</li><li>Sorrow in the first: you seldom laugh.</li><li>The Boy in the seventh: a wife who is not afraid of anybody.</li><li>The Dragon’s Head in the fifth: often, twins.</li></ul>
<p>Nell has Joy in the fifth house, and that is where children and fun belong. She says that she only wanted a dog.</p>
<p>The Judge and the Witnesses do not have houses. They have come from outside.</p>"""),
        ("saypast", "sayings", f"""<h2>If it is in the past</h2><p>The Witness on the right. These are the Atari’s words. Use them until you have your own.</p><ul>{sayings("PAST", "")}</ul>"""),
        ("saynext", "sayings", f"""<h2>If it is next</h2><p>The Witness on the left.</p><ul>{sayings("NEXT", "")}</ul>"""),
        ("sayjudge", "sayings judge", f"""<h2>If it is the Judge</h2><p>There are only eight of these, so they have a little more to say.</p><ul>{judge}</ul>"""),
        ("sayyou", "sayings", f"""<h2>If it is You</h2><p>The Judge, added to your first figure. It is what to do about it.</p><ul>{sayings("YOU", "")}</ul>"""),
        ("stuck", "", """<h2>If it makes no sense</h2><p>It will not, sometimes. You asked about the car, and it is talking about a quarrel.</p>
<ul class="steps"><li><b>Read the question again.</b> See if it is the one that you really had.</li><li><b>Look at the shape.</b> Is it nearly all good? Is one figure there four times? What is missing?</li><li><b>Say it as a story.</b> First this, and next that, and so. The joins are where it gets interesting.</li><li><b>Leave a bit out.</b> If one line means nothing, it means nothing. You are not being marked.</li><li><b>Check the adding.</b> See page @check@.</li></ul>
<h3>Asking again</h3><p>You are allowed to. You will get a different answer, and then you will have two, and you will pick the one you like. That is useful to know. It means that you had chosen already.</p>
<p>If you do want to go on, ask about the next thing. It said that you must wait. So: shall I wait until the spring?</p>
<h3>If it is a horrid one</h3><p>Then it is a horrid one. There are seven bad figures, and none of them has ever hurt anybody. Rub it out with your foot. That is one good thing about sand.</p>"""),
        ("others", "", """<h2>Reading for other people</h2><p>Sooner or later somebody will see you with a stick and say "do me".</p>
<ul class="steps"><li><b>Let them do the poking.</b> It is their question, so it should be their finger.</li><li><b>They need not tell you what it is.</b> Say what the figures say, and let them fit it together. It works better, because they will.</li><li><b>Show them the adding.</b> People love it. They forget that they were nervous.</li><li><b>Stop when they start to talk.</b> That is what you were doing it for.</li></ul>
<h3>Things not to say</h3><p>Do not tell anybody that they are ill, or that somebody is lying to them, or that they are going to come into money. You do not know. If they ask you about something like that, say that it is not that sort of sand.</p>
<h3>And never for a frightened person</h3><p>A chart is no good to somebody who is frightened. They will believe the bad half of it. Put the kettle on instead.</p>
<h3>Do not take money</h3><p>You could take a biscuit. People have been taking money for this for a very long time, and somebody has something to say about them on page @old@.</p>"""),
        ("oneaday", "", """<h2>One a day</h2><p>You do not need the big one every time. Four rows on the back of the shopping list make one figure, and one is enough for a Tuesday.</p>
<h3>In the morning</h3><p>Make your figure before you have looked at your telephone. Read the page, and choose <i>one</i> line to take with you. At bedtime, see if it came up.</p>
<p>It will have come up. That is not because of the dots. If you go about all day with The Meeting in your pocket, you will see meetings. You would have had them anyway, and not noticed.</p>
<h3>Keep them</h3><p>Put each one in your diary, four small rows in the corner. It takes up no room at all. After a month you will have thirty, and about fourteen of the sixteen will have come up, and one of them four times or more. People find it very hard to believe that this is only chance. Toss some coins, and look at that.</p>
<h3>For two</h3><p>Make one each, and add them together. The answer is what sort of day you are going to have with each other. If you both got the same, it is The People, and you had better ask somebody round.</p>
<h3>For the cat</h3><p>Leave a tray of flour on the floor overnight. Count in the morning.</p>"""),
        ("adding", "", f"""<h2>Every pair</h2><p>Find one figure along the top and the other down the side. Where they meet is what they make. Pale gold is a good one, and pale red is a bad one.</p>{table()}
<p>Any figure added to itself makes The People. Any figure added to The People stays as it was.</p>"""),
        ("tale1", "tale", f"""<h2>The speech</h2><p class="part">Part four: a whole reading</p>
<p>It is the end of August, and Nell and George are on the beach. George Ash has known Nell for a long time. He is lying on his front, and he has been quiet since the sandwiches.</p>
<p>"Ivy is getting married in October," he says. Ivy is his sister.</p><p>"I know," says Nell. "I have bought the shoes."</p>
<p>"Mum says that I should make a speech."</p><p>"And will you?"</p><p>George looks at the sea. "I was going to ask you that."</p>
<p>So Nell smooths out a bit of sand with the side of her hand. "Ask that instead. Say it out loud."</p>
<p>"<b>Shall I make a speech at Ivy’s wedding?</b>"</p><p>"Now poke. Go from this side to that side. Do not count."</p>
<p>He pokes. By the third row he has stopped looking at it. By the tenth he is telling her about the hotel, and what they want for parking. When he has done sixteen, she makes him sit up and count.</p>
<p>His first four are Gain, Loss, Joy and Great Fortune.</p><p>"That is not a bad week," says Nell. She does the stacking, and he does the adding. He is good at it. He is an engineer, and he says that it is an exclusive or.</p><p>"It is a what?" says Nell.</p><p>"Never mind," says George. "Seven and eight make Lesser Fortune."</p>"""),
        ("georgechart", "", f"""<h2>What he got</h2>{shield(g)}
<table class="plain"><tr><th>Behind it</th><td>{figure(g[12], 6)}</td><td><b>Red.</b> {SAYS["PAST"][g[12]]}</td></tr><tr><th>Next</th><td>{figure(g[13], 6)}</td><td><b>White.</b> {SAYS["NEXT"][g[13]]}</td></tr><tr><th>The Judge</th><td>{figure(g[14], 6)}</td><td><b>The Meeting.</b> {SAYS["JUDGE"][g[14]]}</td></tr><tr><th>You</th><td>{figure(YOU["george"], 6)}</td><td><b>Great Fortune.</b> {SAYS["YOU"][YOU["george"]]}</td></tr></table>
<p>The Judge has six dots, and that is even, so the adding is right.</p>
<p>The Judge could go either way. One Witness is bad and the other is good. So by the rule on page @judge@ the answer is: <b>{answer(g).lower()}</b>.</p>
<p>"Well, that is a lot of use," says George.</p>"""),
        ("tale2", "tale", """<h2>What it was about</h2><p>"Start at the right," says Nell. "Behind you. It is Red."</p><p>She does not say anything else for a bit. She has found that this is the best thing to do with Red.</p>
<p>"There was a thing about the caravan," says George. "At Easter. I said that she never asks anybody, she just does it, and she said well, somebody has to. And then I said something about Dad."</p>
<p>"Have you talked since?"</p><p>"We have talked about parking."</p>
<p>Nell points to the next one. "White. A quiet spell. It says to sleep on it."</p><p>"I have been sleeping on it since Easter."</p><p>"It does say <i>actually</i> sleep," says Nell.</p>
<p>A small wave comes nearly up to the fifth figure, and thinks better of it.</p>
<p>"And the Judge is The Meeting. Look at it. Two, and then one and one in the middle, and then two. It is two people who get close enough to talk."</p><p>"It takes two," says George. "I am at best one. That is quite rude."</p>
<p>"You asked about a speech," says Nell. "A speech is one person talking, and everybody else has to sit there. Does anything on here look like a speech to you?"</p><p>George looks. There is Joy, twice. There is a Road. There is a Prison in the corner, and he says that will be the car park.</p>
<p>"No," he says.</p>"""),
        ("tale3", "tale", f"""<h2>And you</h2><p>"There is one more to do," says Nell. "Your first figure and the Judge. That is the one that stands for you, so it says what you do about it."</p><p>George adds it up with his finger. Two, two, one, one. He looks it up, and reads it out.</p>
<p>"<i>{SAYS["YOU"][YOU["george"]]}</i>"</p>
<p>Nell laughs so much that she has to lie down. A man with a windbreak turns round.</p>
<p>"You did that," says George.</p><p>"I did not. You did the adding."</p><p>He checks it. It is right.</p>
<p>"It does not say that you should not talk to her," says Nell, when she can. "It says that you do not need two hundred people and a microphone. It is the best figure in the book, that one. It means that you do the slow thing, and it lasts."</p>
<p>George looks at the chart for a while. Then he gets up, and brushes the sand off his knees, and walks down to where the beach is flat and nobody is about. She can see that he has got his telephone out. He puts it away. He walks a bit further, and gets it out again.</p>
<p>Nell eats his crisps.</p>
<p>He is gone for twenty-five minutes. When he comes back, the tide has had the Mothers, and most of the Daughters.</p>
<p>"She says that if I make a speech she will kill me," says George. He looks ten years younger. "She wants me to walk her in."</p>"""),
        ("did", "", """<h2>What Nell did</h2><p>She did not tell him anything that he did not know. It is worth seeing how she did it.</p>
<ul class="steps"><li><b>She made him say the question.</b> It turned out to be the wrong one, and that is very common. You cannot find that out until it has been said.</li><li><b>He did the poking, and most of the adding.</b> So when the end was funny, it was his.</li><li><b>She stopped at Red.</b> She could have said something clever. She left a gap, and he put the caravan in it.</li><li><b>She looked at the shapes.</b> The Meeting looks like two people. You can point at it.</li><li><b>She did not mind that the answer was no use.</b> "It could go either way" was true. The rest of the chart was the reading.</li></ul>
<h3>What the sand did</h3><p>Nothing. It was just as likely to say <i>be pleased</i>, or <i>finish it</i>, or <i>moss does very well</i>. If it had, they would have talked about something else, and he might have got to the caravan another way. Or he might not, and he would have had a nice afternoon.</p>
<p>We did choose this chart, out of 65,536, because it made a good story. You should always ask that about a good story.</p>"""),
        ("bad", "", f"""<h2>A short one that says no</h2><p>They are not all like that. Here is one from a Tuesday. Nell has asked: <i>Will the car get through its test?</i></p>
<table class="plain"><tr><th>Behind it</th><td>{fig("Loss", 6)}</td><td><b>Loss.</b> {SAYS["PAST"][KEY["Loss"]]}</td></tr><tr><th>Next</th><td>{fig("Great Fortune", 6)}</td><td><b>Great Fortune.</b> {SAYS["NEXT"][KEY["Great Fortune"]]}</td></tr><tr><th>The Judge</th><td>{fig("The Prison", 6)}</td><td><b>The Prison.</b> {SAYS["JUDGE"][KEY["The Prison"]]}</td></tr></table>
<p>The Prison is a bad Judge. One Witness is bad and the other is good. So: <b>{ANSWER["BAD", "MIXED"].lower()}</b>.</p>
<p>What got away? The wing mirror, in July. Nell had forgotten about it, or she had tried to. What is next? The long way. A new mirror would take a fortnight to come. The long way is George, with an old one off a car that is nearly the same, and some wire.</p>
<h3>So was it right?</h3><p>It passed. It took George all of Wednesday evening, and the car went through on the Thursday.</p>
<p>You could say that the sand was wrong, since it said that it probably would not. You could say that it was right, since without the chart she would not have thought about the mirror. You can always say one or the other. That is a very good reason not to trust it, and we come back to that on page @works@.</p>"""),
        ("computer", "", f"""<h2>It is a computer</h2><p class="part">Part five: the sums themselves</p><p>A computer has only two things to say, and it says them very quickly. You can call them on and off, or 1 and 0, or odd and even.</p>
<p>When you add two rows in the sand, you say: if they are the same, two dots, and if they are different, one. There is a part in every computer that does exactly that. It is called <b>exclusive or</b>, and George was right.</p>
<table class="plain xor"><tr><th>In the sand</th><th>In the machine</th></tr><tr><td>one and one make two</td><td>1 and 1 make 0</td></tr><tr><td>one and two make one</td><td>1 and 0 make 1</td></tr><tr><td>two and one make one</td><td>0 and 1 make 1</td></tr><tr><td>two and two make two</td><td>0 and 0 make 0</td></tr></table>
<h3>Two bytes</h3><p>Sixteen rows, each odd or even. That is sixteen <b>bits</b>, or two <b>bytes</b>, and it is as much as it takes to store two letters of the alphabet. The whole chart comes out of it, with the Judge and the answer. An Atari from 1977 does it with room to spare.</p>
<h3>And you can go backwards</h3><p>If you know what two figures make, and you know one of them, add them, and you get the other. Lesser Fortune and The Prison make Gain. So Gain and The Prison make Lesser Fortune. Ordinary adding will not do that. You would have to take away.</p>"""),
        ("odds", "", f"""<h2>How likely is it?</h2><p>If every row is as likely to be odd as even, then this is how it goes. We had a program try all 65,536 charts, so nobody had to guess.</p>
<table class="plain"><tr><th>Any one figure, first</th><td>1 in 16</td></tr><tr><th>Any one Judge</th><td>1 in 8, all the same</td></tr><tr><th>Any one figure, as You</th><td>1 in 16</td></tr><tr><th>The People, somewhere on the chart</th><td>59 in 100</td></tr></table>
<h3>And the answers</h3><table class="plain odds">{"".join(f'<tr><td>{k}</td><td><i style="width:{v / 200:.1f}mm"></i></td><td>{'12½' if v == 8192 else round(v / 655.36)} in 100</td></tr>' for k, v in sorted(COUNT["answer"].items(), key=lambda x: -x[1]))}</table>
<p>So "Yes. Easily" and "No. Sorry about that" come up exactly as often as each other. We did not arrange it.</p>
<h3>One dot</h3><p>Go back to your sixteen rows, and suppose that you had tapped one more time in one of them. How much of the chart would be different? Six figures out of the fifteen, or seven. It does not sound like much, until you see which. Both of the Witnesses are always among them.</p>"""),
        ("short", "", f"""<h2>The short way</h2><p>Here is something that hardly anybody is told. You can get from the first four to the Judge without any of the figures in between.</p>
<h3>The Witness on the right</h3><p>Add up all four of your first figures at once, a row at a time. Odd is one, and even is two.</p>
<h3>The Witness on the left</h3><p>Count the dots in each of your first figures. Odd is one, and even is two. The first figure gives you the top row, the second one gives you the next, and so on.</p>
<h3>Try it with Nell’s</h3><div class="line4">{"".join(figure(k) for k in n[:4][::-1])}</div>
<p>They are drawn from right to left, as on the chart. The top rows are 1, 2, 2 and 2. That is 7, which is odd, so one. The second rows are 1, 2, 1, 1, which is 5: one. The third are 2, 1, 1, 2, which is 6: two. The bottom ones are 1, 1, 2, 2, and that is 6: two. One, one, two, two is <b>Lesser Fortune</b>.</p>
<p>The figures have 5, 6, 6 and 7 dots. That is odd, even, even, odd. One, two, two, one is <b>The Prison</b>.</p>
<p>And there they are. Now look at somebody’s four figures, wait for a second, and tell them who their Judge is. Then let them add it up.</p>"""),
        ("full", "", f"""<h2>Nobody is missing but everybody</h2><p>There are fifteen places on the chart, and sixteen figures. So could you have fifteen different ones?</p>
<p>You could, but it does not happen often. Out of the 65,536 charts there are just <b>sixteen</b> that do it. If you made one every day, you would wait about eleven years.</p>{shield(FULL[0], wide=104)}
<p>Here is one. In all sixteen of them, the figure that has been left out is the same one. It is <b>The People</b>.</p>
<h3>Why?</h3><p>Because the only way to make The People is to add a figure to itself, and here there are no two the same. So if everyone is there, then the crowd is not.</p>
<h3>And the dullest one</h3><p>Tap an even number every time, and you get The People fifteen times. That is one chart in 65,536 as well, and it says that it could go either way.</p>"""),
        ("old", "", """<h2>Where it comes from</h2><p class="part">Part six: the old readers</p><h3>The science of the sand</h3><p>In Arabic it is <i>ʿilm al-raml</i>, and that is what it means. People were doing it in North Africa, Egypt and Syria by the 1100s. How long before that, nobody knows. The oldest Arabic books about it that are left were written a hundred years later.</p>
<h3>The man who was bored</h3><p>There is a story about how it began. A man called Idris had nothing to do, so he was drawing in the sand. A stranger asked him what he was doing. Idris said that he was passing the time, and the stranger said that it was no such thing, and taught him what it meant. The stranger was the angel Jibril.</p>
<h3>The man who did not believe it</h3><p>In 1377 the historian Ibn Khaldun wrote a very large book about how the world works, and gave the sand a page or two. He describes it exactly: the rows of dots on paper, or sand, or <i>flour</i>, crossed off in twos, the eight figures, then four, then two, then one, and one more made from the first and the last. You could learn it from him.</p>
<p>Then he says that it is wishful thinking. He says that there are people in towns with no work, who take it up to make a living. There may be somebody somewhere with a real gift for seeing hidden things, he says, and you can tell, because they yawn and stretch first.</p>
<p>We have tried yawning.</p>"""),
        ("aladdin", "", """<h2>You have met it before</h2><p>You know the story of Aladdin. A magician comes all the way from Africa, finds a boy in the street, and says that he is his uncle. He shuts him in a cave with a lamp, and goes home, and thinks that the boy is dead.</p>
<p>In the story as it is told in the <i>Arabian Nights</i>, he then wants to be sure. And this is how he does it. He smooths out his sand, makes his dots, and works out the figures, the <b>mothers and the daughters</b>. He looks for the lamp, and it is not there. So he does it again.</p>
<p>The figures tell him that the boy got out, and that he has the lamp, and a palace, and has married the Sultan’s daughter. The magician is not pleased. He sets off for China at once.</p>
<p>When he gets there, he does the sand again, to find out where the lamp is kept. It is in the palace, and Aladdin has not got it with him. That is when he goes round the streets shouting <i>new lamps for old</i>.</p>
<h3>And there is a brother</h3><p>He is in the sand business as well. When the magician does not come home, the brother gets out his own board, and finds out that he is in a tomb. So he sets off for China too.</p>
<p>They leave this out of the pantomime. It is a pity, as you could easily do it with a tea tray.</p>
<h3>He never asks the right question</h3><p>In all of that, neither of them asks: <i>shall I leave that boy alone?</i></p>"""),
        ("latin", "", """<h2>Into Latin</h2><h3>Hugo</h3><p>In the 1140s, or thereabouts, a man called Hugo, of Santalla, was turning Arabic books into Latin for the Bishop of Tarazona, in Spain. One of them was about this. It is the oldest one in Latin that we have.</p>
<p>He was a careful man. He complained about translators who come to a word that they cannot read, and are too proud to say so, and put down anything they like.</p>
<h3>It got about</h3><p>After that everybody had one. There is a big one, in fifteen old copies, that says it was written by William of Moerbeke, who was a friar and a famous translator. It says that he gave it to his nephew, and told him to keep it a secret. Not everybody believes that it was William. Nobody seems to have believed the nephew.</p>
<h3>It got into trouble</h3><p>In 1277 the Bishop of Paris made a list of things that people were not to read or think. There was a book of geomancy on it, by name. It went on being copied.</p>
<h3>Then it grew</h3><p>In the 1500s Agrippa, who wrote about magic, put the figures round the twelve houses of a horoscope. So you could get the stars out of the ground, and never look up. In his book you can find out who stole something. If the figure in the second house turns up again in the sixth, it was one of the household, or a servant.</p>
<p>By the end of the 1600s, most people had stopped. Then other people began again, and here you are.</p>"""),
        ("poets", "", f"""<h2>Three mentions</h2><h3>Dante is up early</h3><p>In the <i>Purgatorio</i>, which he wrote in the early 1300s, Dante wants to tell you that it was just before dawn, and cold. So he says that it was the hour when the geomancers see their <b>Great Fortune</b> come up in the east. {figure(KEY["Great Fortune"], 5)}</p>
<p>The usual explanation is that he means some stars that make that shape. He does not explain. He thought that you would know.</p>
<h3>Chaucer paints a wall</h3><p>In <i>The Knight’s Tale</i> there is a temple to Mars, the god of war, with his statue in it. Over his head there are two figures shining, and Chaucer gives their names. One is <b>Puella</b> and the other is <b>Rubeus</b>, which are our Girl and Red.</p>
<div class="line4">{fig("The Girl")}{fig("Red")}{fig("The Boy")}</div>
<p>Red belongs to Mars, by the lists. The Girl belongs to Venus. You might wonder if he meant The Boy, who is the same thing upside down, and belongs to Mars too. It would be an easy mistake to make. We have made it.</p>
<h3>Chaucer tells you off</h3><p>That was the Knight. When it is the Parson’s turn, he has a list of wicked nonsense that people believe in. He has the flight of birds, and dreams, and creaking doors, and <b>geomancy</b>, and the gnawing of rats.</p>
<p>We have read this out to the jerboa. She says that she is not a rat.</p>"""),
        ("machine", "", """<h2>The first machine</h2><p>In the British Museum there is a brass plate with a handle, a bit bigger than this book when it is open. It is inlaid with gold and silver, and it was made in the year 1241 or 1242. Muhammad ibn Khutlukh signed it, and his name says that he came from Mosul, in Iraq.</p>
<p>It has dials on it. You turn four of them, and in a little window beside each one there is a figure. That is your first four. There are more dials to set for all the others, down to the Judge, and at the bottom it tells you what they mean.</p>
<h3>It is rather pleased with itself</h3><p>There is writing on it, and the writing is in the voice of the machine. It says that it is the revealer of secrets. It says that it is better than the books.</p>
<h3>Nobody else mentions it</h3><p>The Museum says that there is nothing about such a thing in any of the old writings. We have the machine, and that is all we know.</p>
<h3>The second machine</h3><p>There may have been others in between. But this book goes with a cartridge for the Atari 2600, a games console from 1977. It has no dials. You tap a button for the dots, and it does the stacking and the adding, and shows you every one of the sums, so that you can check.</p>
<p>It is about 785 years late. It does not say that it is better than the books.</p>"""),
        ("cousins", "", """<h2>Cousins</h2><p>Other people count odd and even as well, and have done for a very long time. These two are alive today, and they belong to the people who practise them. This page only says hello.</p>
<h3>Ifá</h3><p>In Ifá, among the Yoruba people of West Africa, a priest called a babalawo casts palm nuts, or a chain with eight halves of a nut on it. That gives two columns of four, side by side. There are 16 of each, so there are 16 × 16 = <b>256</b> signs altogether. Each of the signs has its own verses. In 2005 UNESCO named it as one of the treasures of the world’s spoken heritage.</p>
<h3>Sikidy</h3><p>In Madagascar the diviner takes a handful of seeds, and takes them away two at a time, until there are one or two left. When that has been done sixteen times, there is a square of four by four, and more columns are worked out from it, by the same sum as ours. That square can be <b>65,536</b> different ways, and you have seen that number before.</p>
<h3>And three coins</h3><p>In China, the I Ching has six lines and not four, and each of them is broken or whole. It is much older than any of this, and people do not think that one came from the other. But 1 and 2 are not a difficult idea. You could have had it yourself, on a beach.</p>
<p>We have not put Ifá or sikidy into a toy, and we are not going to.</p>"""),
        ("works", "", """<h2>Does it work?</h2><p>Nobody has shown that it does. But it is very easy to think so, and it is worth knowing why.</p>
<h3>It never quite says</h3><p>Look at "yes, but not for long". If you get it, that was a yes. If you lose it, that was the <i>not for long</i>. If it never comes, then it was not for very long at all.</p>
<h3>You remember the good ones</h3><p>If the sand says <i>somebody will ring</i>, and somebody does, you will tell people about it for years. If nobody rings, you have your tea.</p>
<h3>You go and do it</h3><p>It said to ring her, so George rang her. Then it was right.</p>
<h3>How to find out</h3><p>There is a fair test, and you can do it. You need twenty questions that have a plain yes or no, about things that will be settled within a month, and that you cannot do anything about. Rain on Saturday. The score. Whether the post comes before ten.</p>
<ol><li>Write down the question. Then make the chart.</li><li>Write down yes or no, by the rule on page @judge@, <i>before</i> you find out. If it will not say, toss that one out, and do another.</li><li>At the end, count how many were right.</li></ol>
<p>Then do the same twenty with a coin. There is a page for it at the back. We would like to know how you get on, and so would the coin.</p>"""),
        ("games", "", """<h2>Games</h2><h3>Who is it?</h3><p>For four or more. Everybody makes one figure, in secret, and looks it up. Take turns to read out <i>only</i> the tracks. The others have to point at the figure on page @glance@.</p>
<h3>First to the Judge</h3><p>For two. Take the same four figures, and race. One of you does it the long way and the other does it the short way, from page @short@. Then change over. If you do not get the same Judge, you both have to start again.</p>
<h3>Find the mistake</h3><p>For two. Make a chart, and get one row wrong on purpose. The other one has to find it. They will know that there is a mistake, because of the Judge. It is a very quiet game, and good for trains.</p>
<h3>The full house</h3><p>For one, and a wet week. Find another of the sixteen charts with fifteen different figures. There is one of them on page @full@.</p>
<h3>Agony aunt</h3><p>For three or more. One of you has a problem. It has to be made up, and it has to be awful. One makes the chart. The others get a figure each, and have to give advice as if they <i>were</i> that figure. The Boy will tell you to kick the door in.</p>"""),
        ("where", "", """<h2>Without any sand</h2><p>Ibn Khaldun mentions flour. Here are some others.</p>
<ul class="steps"><li><b>A beach.</b> The best place. Use the wet part, just above the waves, and write from the sea end, so that it goes when you have finished with it.</li><li><b>A flower bed.</b> With a dibber. If you put a bean in every hole, you will get something out of it, whatever the answer was.</li><li><b>A baking tray.</b> With salt in it, or sugar, or flour. Shake it to start again.</li><li><b>A pencil.</b> Dots on squared paper look very smart. Use the back of a bill, and the bill will feel better about itself.</li><li><b>Beans.</b> Take a handful without looking, and take them away in twos.</li><li><b>Cards.</b> Turn over sixteen. Red is one, and black is two.</li><li><b>A bus.</b> Look at the last number on the next sixteen cars. Odd is one, and even is two. You did not choose those either.</li><li><b>Frost,</b> on somebody else’s windscreen. Be quick.</li></ul>
<h3>Or an Atari</h3><p>There is a cartridge. You can play it on a web page, for nothing, and it does the adding up. When it has finished, it draws a code that sends the chart to your telephone. The same page will take marks that you made with a stick, and read them to you, if your adding has let you down.</p>
<p>It is at <a href="https://sablon-2600.retroverse.studio/">sablon-2600.retroverse.studio</a>.</p>"""),
        ("words", "", """<h2>Long words</h2><dl class="words"><dt>Daughters</dt><dd>Figures five to eight, made by stacking the rows of the first four.</dd>
<dt>Figure</dt><dd>Four rows of one dot or two. There are sixteen.</dd>
<dt>Geomancy</dt><dd>From Greek words for <i>earth</i> and <i>telling</i>. The same word is used for feng shui sometimes, and that is something else altogether.</dd>
<dt>House</dt><dd>One of twelve places, borrowed from astrology. If you want those, the first twelve figures on the chart go into them.</dd>
<dt>Judge</dt><dd>The last of the fifteen. It is always even.</dd>
<dt>Mothers</dt><dd>The first four, the ones that you make with your hand.</dd>
<dt>Nieces</dt><dd>The four in the second row.</dd>
<dt>Reconciler</dt><dd>The Judge added to the first Mother. We call it You.</dd>
<dt>Shield</dt><dd>The whole chart, because it is that shape if you draw a line round it and have a kind heart.</dd>
<dt>Witnesses</dt><dd>The two above the Judge.</dd>
<dt>Sablon</dt><dd>It is French for fine sand. It is also what we called the machine.</dd></dl>"""),
        ("marks", "marks16", "<h2>Sixteen rows</h2><p>Right to left, and do not count. One dot or two goes in the box.</p>" + "".join('<table class="blank">' + '<tr><td></td><td></td></tr>' * 4 + "</table>" for _ in range(4))),
        ("mychart", "", f"<h2>And your chart</h2><p>Put your first figure in number 1, at the top right.</p>{empty_chart()}<p>Dots in the Judge: ____ &nbsp; Even? Then you have done it right.</p>"),
        ("own", "own", """<h2>Was it right?</h2><p>Write it down before you find out. The last two are for you to fill in with a tick, and be honest.</p><table class="people"><tr><th>What I asked</th><th>The Judge</th><th>It said</th><th>Sand</th><th>Coin</th></tr>""" + "<tr><td></td><td></td><td></td><td></td><td></td></tr>" * 19 + "</table>"),
        ("own2", "own", """<h2>And some more</h2><table class="people"><tr><th>What I asked</th><th>The Judge</th><th>It said</th><th>Sand</th><th>Coin</th></tr>""" + "<tr><td></td><td></td><td></td><td></td><td></td></tr>" * 21 + "</table>"),
        ("about", "", """<h2>About this book</h2>
<p>SABLON is made by RetroVerse Studios with the help of generative AI models, under the direction of Michael Borck. The models wrote the words of this book, and the program that lays out its pages, does its sums and draws its pictures, the sand included. Michael chose this machine to be built, and asked for a beginner’s book. His questions about it are answered here: whether the figures are turned on their sides, and why it is the first one that is added to the Judge. The full account is at <a href="https://sablon-2600.retroverse.studio/ai-use.html">sablon-2600.retroverse.studio/ai-use.html</a>.</p>
<p>Mistakes may remain. If you find one, please <a href="https://github.com/retroverse-studios/sablon-2600/issues">open an issue or send a pull request</a>.</p>
<p>SABLON is one of <a href="https://fortune.retroverse.studio/">the Fortune Machines</a>, for the Atari 2600.</p>
<h3>Where it came from</h3><p class="fine">The meanings: Wikipedia on geomantic figures, and Serena Powers on geomancy. The history: Pietro B. Rossi, <i>The Circulation of Treatises on Divination and Magic</i>, in <i>Aestimatio</i>, on Hugo, William and 1277. Ibn Khaldun, <i>The Muqaddimah</i>, chapter 1. John Payne’s <i>Alaeddin</i>, and his notes. Agrippa, <i>Of Geomancy</i>, in Robert Turner’s English. Dante, <i>Purgatorio</i> 19. Chaucer, in Skeat’s edition: <i>The Knight’s Tale</i>, about line 2045, and <i>The Parson’s Tale</i>, line 605. The British Museum’s page about the brass instrument, on Google Arts and Culture. Wikipedia on geomancy, Arabic geomancy, Ifá and sikidy.</p>
<p>This book is under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. You may print it, share it and change it, if you say where it came from, share it the same way and do not sell it. The pages are A5, so two fit on a sheet of A4.</p>
<p>It is all for fun.</p>"""),
        ("back", "back", ""),
    ]


CONTENTS = [("start", "Two minutes"), ("ask", "Part one: poking the sand"), ("sixteen", "Part two: the figures"), ("chart", "Part three: the chart"), ("judge", "Yes, no, and so on"),
            ("tale1", "Part four: a whole reading"), ("computer", "Part five: the sums themselves"), ("old", "Part six: the old readers"), ("works", "Does it work?"), ("games", "Games"),
            ("where", "Without any sand"), ("words", "Long words"), ("marks", "Sixteen rows, and an empty chart"), ("own", "Was it right?")]
