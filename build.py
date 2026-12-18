"""Build a self-contained showroom using the supplied posters and traced package outlines."""
import re,math,json,base64,io,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
root=Path(__file__).resolve().parent
photos=Path(sys.argv[1]) if len(sys.argv)>1 else Path('D:/xwechat_files/wxid_oqs5yf1w1g4a22_7a4c/temp/RWTemp')
brand=Path(sys.argv[2]) if len(sys.argv)>2 else Path('C:/Users/HONOR/AppData/Local/Temp/codex-clipboard-4e3bd7fa-64ce-401a-b924-27045b817ea0.jpg')
def data(im,fmt='WEBP',q=87):
 b=io.BytesIO(); im.save(b,fmt,quality=q); return 'data:image/'+fmt.lower()+';base64,'+base64.b64encode(b.getvalue()).decode()
# Natural image coordinates; clockwise contours, internal handle openings separated by '|'.
shapes={
'floor':'M 672 382 L 675 289 Q 679 270 704 275 L 745 277 Q 762 279 763 297 L 767 381 Q 778 397 800 397 Q 829 397 840 355 Q 872 281 934 283 L 1049 284 Q 1120 283 1125 375 L 1131 500 Q 1136 510 1130 541 L 1134 925 Q 1135 980 1100 992 Q 918 1009 686 994 Q 643 987 642 935 L 643 524 Q 636 515 643 498 L 648 428 Q 649 399 672 382 | M 896 379 Q 903 343 929 337 L 1045 334 Q 1060 334 1061 348 L 1065 382 Q 1066 409 1048 405 L 916 396 Q 895 395 896 379',
'spray':'M 836 226 Q 850 221 964 223 Q 1028 223 1058 244 Q 1095 276 1099 303 Q 1100 319 1088 321 L 1065 322 L 1071 375 Q 1095 444 1110 556 Q 1132 708 1121 895 Q 1117 947 1095 953 Q 984 963 861 951 Q 838 940 836 878 Q 832 733 847 695 Q 854 672 882 628 Q 930 562 913 500 Q 895 498 910 469 L 947 379 L 953 319 Q 933 315 926 305 Q 894 360 855 376 Q 866 354 882 327 Q 909 278 896 275 L 835 269 Z',
'soap':'M 905 351 L 910 291 Q 915 273 937 275 L 1001 275 Q 1027 275 1029 298 L 1031 361 Q 1062 374 1090 402 Q 1100 411 1100 425 L 1102 982 Q 1102 1012 1082 1013 L 852 1014 Q 832 1012 831 990 L 833 422 Q 833 404 848 394 Q 870 376 905 360 Z',
'multi':'M 786 377 L 787 342 Q 788 326 807 325 L 809 264 Q 810 240 831 240 L 910 239 Q 932 239 936 254 L 940 325 Q 955 326 956 342 L 957 380 Q 1060 416 1117 502 Q 1172 592 1171 690 Q 1172 740 1161 790 Q 1148 842 1160 868 Q 1179 891 1176 938 Q 1172 992 1133 997 Q 912 1016 689 1000 Q 645 996 648 940 Q 645 866 660 718 Q 664 651 676 551 Q 658 521 685 474 Q 722 415 786 377 | M 1022 606 Q 1041 552 1064 583 Q 1090 608 1099 662 Q 1107 745 1073 777 Q 1055 797 1037 767 Q 1009 706 1022 606',
'pods':'M 610 613 L 613 577 Q 615 562 730 561 Q 844 559 849 574 L 853 614 L 846 629 Q 905 694 915 762 Q 935 864 855 959 Q 830 973 719 972 Q 628 974 607 962 Q 537 900 548 798 Q 549 717 609 643 L 621 625 Z',
'dish':'M 788 513 L 789 470 Q 791 458 812 457 L 817 440 L 790 440 L 793 418 Q 799 404 850 408 Q 867 410 865 419 Q 914 420 939 438 L 931 447 Q 899 434 861 434 L 858 458 Q 875 459 879 477 L 879 509 Q 905 482 931 451 Q 952 425 982 424 L 1104 419 Q 1153 419 1159 485 L 1163 590 Q 1169 604 1163 629 L 1169 948 Q 1166 995 1133 1004 Q 970 1023 809 1007 Q 767 997 770 951 L 771 638 Q 764 615 771 601 L 775 543 Q 777 522 788 513 | M 979 484 Q 984 455 1004 454 L 1092 451 Q 1106 451 1108 469 L 1107 504 Q 1104 528 1085 522 L 995 507 Q 974 503 979 484',
'baby':'M 785 408 L 786 367 Q 786 359 803 355 L 807 282 Q 807 269 824 276 Q 848 265 890 270 Q 922 272 924 296 L 925 355 Q 946 358 943 387 L 946 415 Q 1021 456 1073 539 Q 1134 628 1119 729 L 1102 817 Q 1097 847 1103 867 Q 1104 889 1081 895 L 1035 967 Q 1023 996 970 997 L 739 995 Q 703 990 686 959 Q 641 880 670 711 Q 684 627 734 522 Q 761 460 785 408 | M 975 548 Q 990 538 1009 565 Q 1065 640 1068 676 Q 1072 725 1048 726 Q 1035 730 1019 703 Q 985 648 968 598 Q 955 559 975 548',
'fruit':'M 865 509 L 868 476 L 879 465 L 881 410 Q 882 396 902 398 L 965 400 Q 984 403 983 422 L 983 468 Q 1000 473 999 488 L 1000 510 Q 1089 546 1131 605 Q 1186 680 1168 806 Q 1151 866 1166 889 Q 1177 930 1168 970 Q 1162 994 1133 999 Q 987 1010 780 999 Q 753 993 758 943 L 777 688 Q 783 649 774 624 Q 769 584 810 550 Z | M 1052 706 Q 1064 639 1090 671 Q 1117 706 1116 753 Q 1114 801 1093 826 Q 1076 846 1063 812 Q 1044 766 1052 706',
'night':'M 717 537 Q 724 510 764 501 Q 919 464 1106 448 L 1144 638 Q 1137 681 1084 719 L 759 766 Z',
'day':'M 604 660 L 629 420 Q 629 407 647 411 L 967 427 Q 994 430 997 453 L 979 578 L 1009 579 Q 1030 476 1090 448 Q 1151 417 1210 469 Q 1251 505 1219 571 L 1194 624 Q 1234 656 1236 696 Q 1229 737 1188 755 L 1151 756 Q 1106 829 1045 858 Q 971 895 876 859 Q 843 849 854 797 L 940 690 L 657 690 Z',
'herb':'M 155 722 L 1139 725 L 1136 993 L 814 997 L 813 1016 Q 811 1032 793 1032 L 778 1030 Q 765 1029 766 1015 L 766 997 L 733 997 L 731 1032 L 516 1032 L 516 998 L 155 998 Z'}
# Oil spray uses a closely related, but not identical silhouette.
shapes['oil']='M 814 241 Q 839 236 973 240 Q 1041 240 1067 296 Q 1079 312 1065 318 L 1014 321 L 1014 383 Q 1051 481 1068 588 Q 1095 763 1085 894 Q 1081 947 1060 953 Q 958 964 861 952 Q 835 943 837 848 L 838 736 Q 844 695 872 653 Q 914 589 896 519 Q 881 518 890 490 L 932 381 L 932 336 Q 916 331 910 319 Q 880 368 832 386 Q 897 296 877 284 L 813 282 Z'
items=[
('floor','e556','3d74','拖地花露水','Floor Cologne','居家清洁','#b59ad8','清香配方','拖地后，留下一室草木清香。','地面清洁','适用于常见地板，可用于手动拖地或机器清洁。','2.16 kg','升级版提手装，净含量 2.16 千克。','10','瓶'),
('soap','4c32','20e1','皂露洗衣液','Soap Laundry Liquid','衣物洗护','#afd09e','水果清香','洗后衣物带有淡淡的水果香气。','生物酶配方','低泡易漂洗，适合日常衣物洗护。','1 kg','升级版瓶装，净含量 1 千克。','12.5','瓶'),
('spray','da9f','6a16','衣物渗透清洁剂','Fabric Cleaning Spray','衣物洗护','#95c3e1','定点喷洒','喷头设计，方便对准衣物上的局部污渍。','衣物清洁','用于衣物洗前的局部处理，请依照包装说明使用。','500 mL','升级配方喷瓶，净含量 500 毫升。','40','瓶'),
('dish','a7d4','9d92','洗洁精','Lemon Dish Soap','厨房清洁','#b6ca88','柠檬香型','清洗餐具时，闻见清新的柠檬香。','无磷配方','按压取用，为日常餐具清洗而设计。','2.18 L','带提手的泵头装，净含量 2.18 升。','20','瓶'),
('pods','5a71','005a','留香洗衣凝珠','Scented Laundry Pods','衣物洗护','#e0aec1','两款香型','玫瑰与海洋，两种香型可选。','水溶外膜','机洗时整颗投入，保持双手干燥，勿撕开外膜。','500 g','每颗 10 克，每罐 50 颗。','59.9',''),
('multi','0c0a','d6f6','多酶酵素洗衣液','Lavender Laundry Liquid','衣物洗护','#b6a0d6','薰衣草香型','洗护之间，衣物萦绕淡淡薰衣草香。','生物酶配方','洗护合一，低泡易漂洗。','2 kg','升级版提手装，净含量 2 千克。','18','瓶'),
('oil','8d60','070a','强力油污净','Kitchen Degreaser','厨房清洁','#8db6d6','厨房去油','用于厨房油污表面的日常清洁。','喷头设计','对准需要清洁的位置按压喷头，按包装说明擦拭。','500 mL','喷瓶装，净含量 500 毫升。','10','瓶'),
('baby','d240','','母婴洗衣液','Mother & Baby Laundry','衣物洗护','#cdb3d9','淡淡清香','柔和香气，陪伴日常衣物洗护。','易漂易洗','用于母婴衣物洗护，按包装说明取量。','2 kg','升级版带提手瓶装，净含量 2 千克。','28','瓶'),
('fruit','0c2d','','多酶酵素洗衣液','Fruit Laundry Liquid','衣物洗护','#afc996','水果香型','水果清香款，洗后衣物带有淡淡果香。','生物酶配方','温和洁净，适合全家日常衣物洗护。','2 kg','升级版瓶装，净含量 2 千克。','18','瓶'),
('day','8954','','悬浮芯卫生巾','Floating Core · Day','日常护理','#9bcce5','日用超薄','日用款，长度为 245 毫米。','悬浮芯设计','轻薄贴合，为日间使用而设计。','8 片 / 包','每包 8 片，单片独立取用。','10','包'),
('night','77af','','悬浮芯卫生巾','Floating Core · Night','日常护理','#93a7d3','夜用超薄','夜用款，长度为 290 毫米。','悬浮芯设计','夜间使用的加长款式。','6 片 / 包','每包 6 片，单片独立取用。','10','包'),
('herb','86d0','','药都本草灸','Banyan Family · Herbal','榕树家','#dbbc83','榕树家','榕树家药都本草灸，山水图案礼盒包装。','草本填料','产品海报标注内置草本填料。','10 盒 / 条','每条 10 盒，每盒 10 支。','300','条')]
def parse(s):
 a=iter(re.findall(r'[MLQCZ]|-?[\d.]+',s)); pts=[]
 def xy():return (float(next(a)),float(next(a)))
 for op in a:
  if op in ['M','L']:pts.append(xy())
  if op in ['Q','C']:
   cs=[pts[-1]]+[xy() for j in range(2 if op=='Q' else 3)]
   for j in range(1,7):
    t=j/6; v=cs
    while len(v)>1:v=[tuple(x*(1-t)+y*t for x,y in zip(i,k)) for i,k in zip(v,v[1:])]
    pts.append(v[0])
 return pts
def photo(pref,month):return Image.open(next((photos/f'2026-{month}').glob('9e20*/'+pref+'*.jpg'))).convert('RGB')
guides=json.loads((root/'guides.json').read_text(encoding='utf-8-sig'))
def embedded(file,mime):return 'data:'+mime+';base64,'+base64.b64encode((root/'media'/file).read_bytes()).decode()
records=[]
for key,p,l,name,en,cat,col,*info in items:
 im=photo(p,'11'); paths=[parse(s) for s in shapes[key].split('|')]; pts=paths[0]; x,y=map(math.floor,map(min,zip(*pts))); r,b=map(math.ceil,map(max,zip(*pts))); crop=im.crop((x,y,r,b)); w,h=crop.size
 norm=[[[round((u-x)/w,5),round((v-y)/h,5)] for u,v in path] for path in paths]; mask=Image.new('L',(w,h)); dr=ImageDraw.Draw(mask)
 for j,path in enumerate(paths):dr.polygon([(u-x,v-y) for u,v in path],fill=255 if j==0 else 0)
 crop.putalpha(mask.filter(ImageFilter.GaussianBlur(.55)));crop.thumbnail((900,850));im.thumbnail((930,930));rec=dict(key=key,name=name,en=en,cat=cat,color=col,info=info[:6],price=info[6],unit=info[7],ratio=w/h,paths=norm,front=data(crop),poster=data(im));
 if l:detail=photo(l,'12');detail.thumbnail((580,16000));rec['detail']=data(detail,q=78)
 rec['headline'],rec['intro']=guides[key]
 if key=='baby':rec.update(video=embedded('baby.mp4','video/mp4'),cover=embedded('baby-cover.jpg','image/jpeg'))
 else:rec['audio']=embedded(key+'.mp3','audio/mpeg')
 records.append(rec)
logo=Image.open(brand).convert('RGB').resize((1228,1228)).crop((258,509,968,722)); alpha=logo.convert('L').point(lambda v:min(255,max(0,(v-167)*3.3)));logo=Image.new('RGBA',logo.size,'white');logo.putalpha(alpha);logo.thumbnail((520,156))
html=(root/'stage.html').read_text(encoding='utf8').replace('@@LOGO@@',data(logo,'PNG')).replace('@@ITEMS@@',json.dumps(records,ensure_ascii=False,separators=(',',':'))).replace('@@THREE@@',base64.b64encode((root/'three.module.min.js').read_bytes()).decode()).replace('@@SCRIPT@@',(root/'stage.js').read_text(encoding='utf8'));(root/'index.html').write_text(html,encoding='utf8')
