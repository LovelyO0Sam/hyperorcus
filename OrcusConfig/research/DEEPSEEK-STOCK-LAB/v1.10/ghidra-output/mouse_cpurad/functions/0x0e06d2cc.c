
void FUN_0e06d2cc(void)

{
  char *pcVar1;
  int *piVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  int iVar5;
  char extraout_r1;
  int iVar6;
  int extraout_r3;
  undefined8 uVar7;
  
  uVar3 = DAT_0e06d4ac;
  piVar2 = DAT_0e06d4a8;
  pcVar1 = DAT_0e06d4a4;
LAB_0e06d2d4:
  FUN_0e06e704();
  if (*pcVar1 != '\0') goto LAB_0e06d30a;
  FUN_0e06a870();
  iVar6 = *piVar2;
  if (iVar6 != 0) goto LAB_0e06d32a;
  uVar7 = FUN_0e06d244(*(undefined2 *)(DAT_0e06d4b0 + 0x42));
  iVar6 = (int)((ulonglong)uVar7 >> 0x20);
  if ((int)uVar7 != 1) goto LAB_0e06d370;
LAB_0e06d2f2:
  do {
    FUN_0e080470(uVar3,1);
    do {
      do {
        while( true ) {
          iVar6 = FUN_0e06d244(8);
          if (iVar6 == 0) {
            FUN_0e080470(uVar3,1);
          }
LAB_0e06d30a:
          iVar6 = FUN_0e08046a(uVar3);
          if (((iVar6 == 1) || (iVar6 = FUN_0e08046a(DAT_0e06d4b8), iVar6 == 1)) ||
             (iVar6 = FUN_0e08046a(DAT_0e06d4bc), iVar6 == 1)) {
            FUN_0e06e704();
            iVar6 = FUN_0e08046a(DAT_0e06d4b4);
            if (iVar6 == 1) {
              FUN_0e06ed84();
            }
            else {
              iVar6 = FUN_0e06fff0();
              if (iVar6 != 1) {
                FUN_0e06e634();
                FUN_0e06e704();
                FUN_0e06dda0();
                FUN_0e06c618();
                FUN_0e06e704();
                FUN_0e06acd8();
                FUN_0e06d844();
                FUN_0e06e704();
                iVar6 = FUN_0e0729d8();
                if (iVar6 != 0) {
                  FUN_0e06e704();
                  iVar5 = FUN_0e072a8c(iVar6);
                  if (iVar5 == 1) {
                    FUN_0e0728ec(iVar6);
                  }
                  else if (iVar5 == 0) {
                    FUN_0e072a48(iVar6);
                  }
                  FUN_0e06e704();
                }
                FUN_0e06e704();
                iVar6 = FUN_0e06fff0();
                if (iVar6 == 0) {
                  FUN_0e07077c();
                  FUN_0e06ffb8(0);
                }
                else {
                  iVar6 = FUN_0e06fff0();
                  if (iVar6 == 1) {
                    FUN_0e0745d8();
                    FUN_0e06c594();
                    FUN_0e06fffc();
                  }
                }
                FUN_0e06e704();
                FUN_0e06df20();
                thunk_FUN_0e06d078();
                FUN_0e069a94();
                FUN_0e080470(uVar3,0);
                FUN_0e080470(DAT_0e06d4d0);
                if (*DAT_0e06d4d4 != '\0') {
                  *DAT_0e06d4d4 = extraout_r1;
                  uVar4 = DAT_0e06d4bc;
                  *DAT_0e06d4d8 = extraout_r1;
                  iVar6 = FUN_0e08046a(uVar4);
                  if (iVar6 == 0) {
                    FUN_0e0734fc();
                  }
                }
                FUN_0e06e704();
                FUN_0e06e858();
                FUN_0e06d2c0();
                goto LAB_0e06d2d4;
              }
              FUN_0e06ed84(2);
              *(undefined4 *)(DAT_0e06d4c4 + 0xff0) = DAT_0e06d4cc;
              FUN_0e085400(1000);
            }
          }
          else {
            *DAT_0e06d4c0 = *DAT_0e06d4c0 + -1;
            iVar6 = FUN_0e08046a();
            if (iVar6 != 0) {
              FUN_0e07e2f8(0x61b,0);
              goto LAB_0e06d2d4;
            }
            FUN_0e06ed84(3);
            *(undefined4 *)(DAT_0e06d4c4 + 0xff4) = DAT_0e06d4c8;
            disableIRQinterrupts();
          }
          FUN_0e06d1b0();
          iVar6 = extraout_r3;
LAB_0e06d32a:
          if (iVar6 != 0x11) break;
          uVar7 = FUN_0e06d244(*(undefined2 *)(DAT_0e06d4b0 + 0x42));
          iVar6 = (int)((ulonglong)uVar7 >> 0x20);
          if ((int)uVar7 == 0) goto LAB_0e06d2f2;
LAB_0e06d33c:
          iVar6 = FUN_0e06d244(*(undefined2 *)(iVar6 + 0x49));
          if (iVar6 == 0) goto LAB_0e06d2f2;
        }
        if (iVar6 == 0x10) {
          uVar7 = FUN_0e06d244(*(undefined2 *)(DAT_0e06d4b0 + 0x42));
          iVar6 = (int)((ulonglong)uVar7 >> 0x20);
          if ((int)uVar7 != 1) goto LAB_0e06d33c;
          goto LAB_0e06d2f2;
        }
      } while (iVar6 != 1);
      uVar7 = FUN_0e06d244(*(undefined2 *)(DAT_0e06d4b0 + 0x42));
      iVar6 = (int)((ulonglong)uVar7 >> 0x20);
      if ((int)uVar7 == 0) break;
LAB_0e06d370:
      iVar6 = FUN_0e06d244(*(undefined2 *)(iVar6 + 0x49));
    } while (iVar6 != 1);
  } while( true );
}

