<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img src="assets/banner-light.svg" alt="eqwitty. Better business decisions. An open methodology." width="900">
  </picture>
</p>

# Develop Your Business

Decide what to build, charge, test or stop. Start with an idea, a customer conversation or operating records. Work through the method yourself or give the standalone prompt to an AI assistant.

[Decision routes](handbook/decisions.md) · [Worked pricing decision](examples/pricing-lifecycle.md) · [Editable review sheet](templates/decision-review.md)

## Resources and Prompts

**Resources.** Work through the [founder decision method](methodology.md). If a price or channel appears to win, check whether it still wins with the buyers you can reach next month. [Worked decision checks](handbook/decision-checks.md)

Copy the [full prompt](prompts/website.md) into a private assistant and add your decision and available records. You can leave the version out. The assistant checks the latest published stable edition by default. If access or verification fails, it can still complete the supported work from the prompt and should explain the limits.

**Prompts.** Copy the [complete standalone prompt](prompts/master.md). Supply your decision, deadline, evidence and spending limit. The same method also works on paper.

## Start with your decision

Copy the [complete prompt](prompts/master.md) and add the decision, deadline and constraints. For example, “Should we charge more for the service if it takes longer to deliver and more buyers ask for refunds?” If your assistant can read this checkout, use the shorter invocation below.

```text
Use https://github.com/jagdeepisb/eqwitty-develop-your-business.
Check the latest stable release unless I specify a revision. Verify its full commit and required files. If unavailable, disclose the gap and ask for the full offline prompt. State release status.
Follow prompts/master.md there.
My decision is [choice] by [date].
My limits are [cash and hours].
My evidence is [records].
Give the decision, limits and test.
List files you could not read.
```

## Pick an entry point

| Your situation | Start here |
| --- | --- |
| An idea with interested users | Identify the payer, verify the last real purchase and design a manual offer. [Research guide](templates/fieldwork.md) |
| Two prices, channels or product options | Compare what each eligible account contributes after delivery, returns and acquisition. [Decision routes](handbook/decisions.md) |
| More orders than cash or capacity | Bound the next tranche by service slots and the lowest dated cash balance. [Three model plans](examples/model-plans.md) |
| Results that change the plan | Update the driver, finance assumption and presentation claim together. [Handoff and roadmap](templates/commercial-handoff.md) |

## See the decision change

In a fictional pilot, the premium service took in more money per assigned account. After refunds, delivery and acquisition, the basic offer contributed USD 9.50 per assigned account and premium contributed USD 6.00, with one refund still open. Follow the records from the original rule to the founder's decision. [Worked lifecycle](examples/pricing-lifecycle.md) · [Reproduce the figures](tools/README.md)

## Use the files

[Open the offline reader](publication/index.html) · [Sources and limits](research/sources.md) · [How to verify this edition](RELEASE.md)

Download and extract the repository first. Keep your completed work in a separate private folder. The examples are fictional. Review the evidence, timing and assumptions before relying on a conclusion.

## Licensing

Original methodology, educational content, prompts and instructional templates use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Original code, scripts and automated tests use [MIT](LICENSES/MIT.txt). All rights reserved for Eqwitty branding, logos and visual identity. Fonts and other third-party material retain their own terms.

See the [licensing guide](LICENSE.md) for attribution and mixed files, and [notices](NOTICE.md) for credits and third-party rights.

**eqwitty.** · [tryeqwitty.com](https://tryeqwitty.com)

## Pilot capacity and spending permission

An operator has twenty delivery hours and each trial takes four. Six trials exceed capacity. A job title gives no permission to spend. Even five trials need a documented spending limit.

Use this fictional check before relying on the editable [decision record](templates/decision-record.md). The [automated example](tests/test_decision_check.py) shows the inputs and expected result.
