# Building a caption assistant for a TV newsroom

## What the job needed

The role I chose, a digital video producer at a local TV news station, centered on copy. Every post needs its own caption, and each caption has to fit the platform it lands on. That work also has to stay on-brand alongside the digital and social leads, with analytics shaping what gets made next.

I know this work firsthand. I've written captions for journalistic videos, and it is tedious, especially since you have to change the caption style for every platform. A caption that fits one account rarely fits another without rewriting.

That's where I saw an opening. A written style guide spells out how captions should sound on each platform, so I built a system that follows that guide for me.

## What I built

The system has two parts: one writes captions by itself every day at noon, and the other, an AI agent, answers when someone types in a question.

I split it this way because the two jobs behave differently. The steps for writing captions never change (write, check, save), so that part runs on a timer every day. The information I need from the agent changes with every question, so it has to figure out what to look up each time.

The agent can search the station's past posts and count them by content type, like sports or breaking news, or by day. It can't see views or likes, because the saved posts don't include them.

One feature I'm especially proud of is that the agent pushes back. When someone asks it to change the style guide with no data to support the change, it rejects the idea. The style guide exists to do what's best for each platform based on past data and trends. If simply telling the agent to change it worked, anyone (including me) could make personal changes that would hurt the content.

![The caption workflow's latest result on the production page](../caption-workflow.png)

The system wrote and checked these captions by itself at noon Pacific (20:00 UTC). Nobody pressed a button.

For now it captions the same saved story each day. In a newsroom, it would start whenever a video is approved for posting.

## How I know it works

I tested the agent with five questions, each with a correct answer I counted myself from the saved posts. One is a request it should turn down.

The hardest asked: "How many posts went up before noon Pacific time on November 24, 2026?" The answer is 25.

At first, the agent failed. It had the right data, but it struggled with converting between time zones. My fix was to have plain code do the time zone math instead of the AI model. After that change, it passed in all 12 runs I recorded on December 8.

That failure taught me something useful: the AI understood the question, but exact math like time conversions is better left to plain code that gets it right every time.

## Why it matters

This system cuts down the tedious work that goes into caption writing, so the time can go toward creating a quality, engaging video or post.
