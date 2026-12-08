# Office Agents

**ရုံးငယ်တွေမှာ အပတ်တိုင်း ထပ်လုပ်ရတဲ့ စာရွက်စာတမ်းအလုပ်အတွက် အခမဲ့ open-source AI agents။**

CV ကို job spec နဲ့ နှိုင်းတယ်။ Crew certificate သက်တမ်းကို office timezone နဲ့ စစ်တယ်။ Client မေးခွန်းကို ကိုယ့် FAQ ထဲက အချက်နဲ့ပဲ ပြန်တယ်။ Quote နဲ့ invoice ကို လူတစ်ယောက် ပြန်စစ်လို့ရတဲ့ မူကြမ်းထုတ်တယ်။

Recruitment agency၊ crew/manning agency၊ shipping နဲ့ logistics ရုံး၊ spreadsheet နဲ့ စာရွက်စာတမ်းနဲ့ နေ့စဉ်လုပ်နေတဲ့ အခြားရုံးငယ်တွေအတွက် ရေးထားပါတယ်။ နေရာမရွေး သုံးနိုင်ပါတယ်။

Skill နဲ့ code က [MIT license](LICENSE) အရ အခမဲ့ပါ။ တပ်ဆင်ပေးခြင်း၊ hosting၊ စိတ်ကြိုက်ပြင်ခြင်းက [Next Wave Fusion](https://codehub.nextwavefusion.com/) ရဲ့ optional အခပေးဝန်ဆောင်မှုပါ။

ဒါက ဒီစာမျက်နှာရဲ့ မြန်မာဘာသာ ပြန်ဆိုချက်ပါ။ မူရင်းက [README.md](README.md) (English) ဖြစ်ပါတယ်။ ဘာသာစကားအသစ် ထပ်ထည့်ချင်ရင် [docs/i18n/README.md](docs/i18n/README.md) ကို ကြည့်ပါ။

## ဘာသာစကား

| Language | File | ဘာကို ပြန်ထားလဲ |
| --- | --- | --- |
| English | [README.md](README.md) | မူရင်း |
| Burmese | [README.my.md](README.my.md) | ဒီစာမျက်နှာ |

ဈေးနှုန်းစာမျက်နှာက English လိုပဲ ထားပါတယ်။ [PRICING.md](PRICING.md)။ ဈေးဂဏန်းကို ဒီမှာ ထပ်မရေးပါ။ စာရင်းနှစ်ခု ကွဲမသွားအောင်ပါ။

## ဘယ်သူ့အတွက်လဲ

- Job spec နဲ့ CV နှိုင်းတဲ့ recruitment agency
- Passport၊ medical၊ သင်တန်းသက်တမ်း မှတ်ထားတဲ့ crew/manning agency
- Client ကို ပြန်ကြားပြီး quote ထုတ်တဲ့ shipping နဲ့ logistics ရုံး
- အပတ်တိုင်း စာရွက်စာတမ်းအတူတူ ပြန်လုပ်ရတဲ့ အခြားရုံးငယ်

ဒီ agents က မူကြမ်း၊ အမှတ်၊ စာရင်းပဲ ထုတ်ပေးပါတယ်။ ဘယ်သူ့ကို ခန့်မယ်၊ ဘယ်စာကို ပို့မယ်၊ ဘယ် invoice ကို ထုတ်မယ်ဆိုတာ လူက ဆုံးဖြတ်ပါတယ်။ ဒါက ဥပဒေ၊ ဆေး၊ အခွန်၊ ဒါမှမဟုတ် အလံနိုင်ငံ အာဏာပိုင်အဖွဲ့ရဲ့ အကြံဉာဏ် မဟုတ်ပါ။

## စက္ကန့် ၃၀ quickstart

Python 3.9 ဒါမှမဟုတ် အဲဒီထက် မြင့်တဲ့ version လိုပါတယ်။ Repo ကို clone လုပ်ပြီး နမူနာ expiry report ကို run ကြည့်ပါ။ လူအမည်အတု၊ ကုမ္ပဏီအတုတွေနဲ့ ရေးထားတဲ့ နမူနာပါ။ Network မသုံးပါ။

```bash
git clone https://github.com/Jaysi88/office-agents.git
cd office-agents
python3 skills/crew-cert-tracker/scripts/expiry_report.py \
  --csv skills/crew-cert-tracker/examples/demo-crew-register.csv \
  --timezone Europe/London \
  --as-of 2026-12-01
```

နမူနာကို 2026 ဒီဇင်ဘာ ၁ ရက်မှာ တည်ထားလို့ [နမူနာ report](skills/crew-cert-tracker/examples/demo-expiry-report.md) နဲ့ တူပါတယ်။ တကယ့်စာရင်းအတွက် `--as-of` ကို ဖြုတ်ပြီး ရုံးရဲ့ IANA timezone ကို ထည့်ပါ။ ဒီနေ့ဆိုတာ အဲဒီ timezone ရဲ့ ပြက္ခဒိန်ရက်ပါ။ သန်းခေါင်နားမှာ server ရက်နဲ့ မတူနိုင်ပါ။

Cursor၊ Claude၊ Grok Bot ဒါမှမဟုတ် `SKILL.md` ဖတ်နိုင်တဲ့ agent မှာ သုံးချင်ရင်—

```bash
npx skills add Jaysi88/office-agents
```

Skill တစ်ခုတည်း—

```bash
npx skills add Jaysi88/office-agents --skill cv-screener
```

ပြီးရင် agent ကို skill နဲ့ ကိုယ့်ဖိုင်တွေ ပြပါ။ ဥပမာ—

```text
Use the cv-screener skill.
Spec: skills/cv-screener/examples/job-spec.md
CVs: skills/cv-screener/examples/cvs/
Run the rubric checker. Do not contact anyone.
```

`SKILL.md` တစ်ဖိုင်တည်းကို agent ထဲ ထည့်ပြီး ပြောလည်း ရပါတယ်။ Layout က [agent-skills](https://github.com/Jaysi88/agent-skills) နဲ့ အတူတူပါ။ Grok Bot မှာ အမြဲတမ်း သုံးမယ့် ညွှန်ကြားချက်က [bots/](bots/README.md) မှာ ပါတယ်။

Offline test—

```bash
python3 scripts/run_tests.py
```

Command တွေကို English လိုပဲ ထားပါတယ်။ ပြန်ဆိုရင် command မှားနိုင်လို့ပါ။

## Agents

| Agent | ဘာလုပ်လဲ |
| --- | --- |
| [cv-screener](skills/cv-screener/SKILL.md) | CV ကို job spec တစ်ခုနဲ့ နှိုင်းပြီး CV ထဲက စာကြောင်း၊ လိုနေတာ၊ interview မေးခွန်းပါတဲ့ shortlist ရေးတယ်။ |
| [crew-cert-tracker](skills/crew-cert-tracker/SKILL.md) | CSV ကနေ crew document သက်တမ်းကုန်တာ၊ ကုန်တော့မယ့်တာကို ပြတယ်။ Excel template ပါတယ်။ Office timezone နဲ့ offline လုပ်လို့ရတယ်။ |
| [inquiry-faq-bot](skills/inquiry-faq-bot/SKILL.md) | FAQ ထဲက အချက်နဲ့ပဲ WhatsApp၊ Telegram၊ email reply မူကြမ်းရေးတယ်။ FAQ မှာ မပါရင် လူဆီ လွှဲတယ်။ |
| [quote-invoice-drafter](skills/quote-invoice-drafter/SKILL.md) | အတိုချုပ် brief ကနေ quote သို့မဟုတ် invoice မူကြမ်းကို Markdown နဲ့ HTML ထုတ်တယ်။ ငွေကြေးကို ကိုယ်သတ်မှတ်တယ်။ Tax နဲ့ ဘဏ်အကောင့်ကို အချက်မရှိရင် မထည့်ပါ။ |

Folder တိုင်းမှာ ညွှန်ကြားချက်၊ template၊ အတုနမူနာ၊ ပြီးတော့ ဂဏန်းတွက်ဖို့ လိုရင် standard-library script နဲ့ test ပါပါတယ်။

## အခမဲ့ နဲ့ အခပေး

**အခမဲ့** — ဒီ repo ထဲက skill၊ template၊ နမူနာ၊ script အားလုံး။ ကိုယ့်ဖိုင်၊ ကိုယ့် chat tool နဲ့ မောင်းပါ။

**အခပေး (မဝယ်လည်း အခမဲ့ skill က အလုပ်လုပ်တယ်)** — FAQ နဲ့ letterhead ထည့်ပေးခြင်း၊ agent တစ်ခု hosting၊ ကိုယ့်ပုံစံအတိုင်း ပြင်ပေးခြင်း။ ဈေးက အစပြုဈေးပါ။ [PRICING.md](PRICING.md)။ ပြောင်းနိုင်ပါတယ်။

USDT ပဲ ပို့ပါ။ အောက်က ဇယားမှာ ရေးထားတဲ့ network ပေါ်မှာပဲ ပို့ပါ။ BEP20 နဲ့ ERC20 က `0x` address အတူတူပါ။ Wallet ထဲမှာ ကိုက်ညီတဲ့ network ကို ရွေးပါ။ NFT မပို့ပါနဲ့။ ပမာဏကြီးရင် အနည်းငယ် အရင်စမ်းပို့ပါ။ မပို့ခင် address ကို ကျွန်ုပ်တို့နဲ့ အတည်ပြုပါ။ ပို့ပြီးရင် transaction hash နဲ့ invoice နံပါတ်ကို email ပို့ပါ။ Address ပြောင်းနိုင်ပါတယ်။ နောက်ဆုံး version နဲ့ ကိုက်မှ ဒီစာမျက်နှာက မှန်ပါတယ်။ အသေးစိတ်က pricing စာမျက်နှာမှာပါ။

| What you send | Network | Address |
| --- | --- | --- |
| USDT | Tron (TRC20) | `TRuMb8F2DRAnAkkJq28e72SwxSaQjGDNth` |
| USDT | BNB Smart Chain (BEP20) | `0xf8766be6d62f80c7e5f37af4a07f4faca0dac9fe` |
| USDT | Ethereum (ERC20) | `0xf8766be6d62f80c7e5f37af4a07f4faca0dac9fe` |
| Binance Pay (Binance app) | Binance app. Name shown: DreamFaith | https://app.binance.com/uni-qr/2VuuSfAT |

## ကိုယ့်ဖိုင်

Script တွေက local ဖိုင်ကို ဖတ်ပြီး report ရေးပါတယ်။ ဘယ်ကိုမှ upload မလုပ်ပါ။ CV ဒါမှမဟုတ် crew list ကို hosted chatbot ထဲ ကူးထည့်ရင် အဲဒီ product ရဲ့ စည်းကမ်းအတိုင်းပါ။ တကယ့် register၊ တကယ့် CV၊ ဘဏ်အကောင့်ကို git ထဲ မထည့်ပါနဲ့။ နမူနာတွေက အမည်အတု၊ `@example.com`၊ `DEMO-` နံပါတ်တွေပါ။

## Demo

Screenshot နဲ့ GIF ကို ဒီ version မှာ မထည့်ရသေးပါ။ တကယ်ရိုက်ထားတဲ့ ဖိုင်ရရင် `docs/media/demo.gif` မှာ ထားပြီး ဒီလို ပြပါ။

```markdown
![Office Agents demo](docs/media/demo.gif)
```

[docs/media/README.md](docs/media/README.md) ကို ကြည့်ပါ။ ပုံအတု မထည့်ပါနဲ့။

အဲဒီမတိုင်ခင် နမူနာတွေက demo ပါ—

- [CV shortlist](skills/cv-screener/examples/shortlist.md)
- [Certificate report](skills/crew-cert-tracker/examples/demo-expiry-report.md)
- [FAQ replies](skills/inquiry-faq-bot/examples/replies.md)
- [Draft quote](skills/quote-invoice-drafter/examples/demo-quote.md) နဲ့ [HTML](skills/quote-invoice-drafter/examples/demo-quote.html)

## Roadmap

ရက်မသတ်မှတ်ပါ။ လုပ်ချင်တဲ့ စာရင်းပါ။ ကတိမဟုတ်ပါ။

- README ဘာသာပြန် ထပ်ထည့်ခြင်း။ [docs/i18n/README.md](docs/i18n/README.md)
- Reminder စာကို ဘာသာပြန်ချင်ရင် ရုံးက ရေးပေးတဲ့ အသုံးအနှုန်းစာရင်းနဲ့ပဲ ပြန်မယ်။ အချက်အလက် အသစ် မထည့်ပါ
- လူက မူကြမ်းကို စစ်ပြီးမှ quote PDF
- Email၊ Telegram၊ WhatsApp ချိတ်ဆက်မှုက managed tier မှာပါ။ အခမဲ့ repo ထဲ မထည့်ပါ

## ပါဝင်ဆောင်ရွက်ရန်

[CONTRIBUTING.md](CONTRIBUTING.md) ကို ကြည့်ပါ။ အမှားနဲ့ နောက် agent အကြံကို [GitHub issues](https://github.com/Jaysi88/office-agents/issues) မှာ ဖွင့်ပါ။

## Star

Skill တစ်ခုက ရုံးအလုပ်တစ်ခုကို အချိန်ကုန်သက်သာစေရင် ဒီ repo ကို star လုပ်ပေးပါ။ အခြားရုံးက ရှာတွေ့အောင်ပါ။

## ရုံးအတွက် တပ်ဆင်ပေးရမလား

Skill တွေက အခမဲ့ပါ။ Letterhead၊ FAQ၊ client သုံးနေတဲ့ channel ပေါ်မှာ တင်ပေးစေချင်ရင် [Next Wave Fusion](https://codehub.nextwavefusion.com/) က အခပေး setup ဒါမှမဟုတ် လစဉ်ဝန်ဆောင်မှုအနေနဲ့ လုပ်ပေးပါတယ်။

- Email: [jay@nextwavefusion.com](mailto:jay@nextwavefusion.com)
- X: [@JayTun5](https://x.com/JayTun5)
- ဈေးနှုန်း: [PRICING.md](PRICING.md)

## License

[MIT](LICENSE) — Copyright Next Wave Fusion / Si Thu Tun
