
void FUN_0e06becc(undefined4 param_1,uint param_2)

{
  char cVar1;
  uint extraout_r1;
  uint extraout_r1_00;
  ushort uVar2;
  int iVar3;
  int iVar4;
  byte bVar5;
  int iVar6;
  int iVar7;
  uint uVar8;
  
  bVar5 = 0;
  iVar7 = 0;
  iVar6 = DAT_0e06bf80 + -7;
  iVar4 = DAT_0e06bf80;
  uVar8 = param_2;
  do {
    if (*(char *)(iVar4 + -7) == '\0') {
      bVar5 = bVar5 + 1;
    }
    else if (*(char *)(iVar4 + -5) != '\0') {
      iVar3 = iVar7 * 0xc + iVar6;
      uVar2 = *(short *)(iVar3 + 3) + 1;
      param_2 = (uint)uVar2;
      *(ushort *)(iVar3 + 3) = uVar2;
      if (param_2 == *(ushort *)(iVar3 + 5) - 1) {
        FUN_0e06bd88(*(undefined1 *)(iVar4 + -6),1,iVar4,iVar3,param_1,uVar8);
        param_2 = extraout_r1;
      }
      else if (param_2 == *(ushort *)(iVar3 + 5)) {
        *(undefined1 *)(iVar3 + 3) = 0;
        *(undefined1 *)(iVar3 + 4) = 0;
        FUN_0e06bd88(*(undefined1 *)(iVar4 + -6),0,iVar4,iVar3,param_1,uVar8);
        cVar1 = *(char *)(iVar4 + -5);
        param_2 = extraout_r1_00;
        if (cVar1 != -1) {
          *(char *)(iVar4 + -5) = cVar1 + -1;
          if (cVar1 == '\x01') {
            *(undefined4 *)(iVar4 + -7) = 0;
            *(undefined4 *)(iVar4 + -3) = 0;
            *(undefined4 *)(iVar4 + 1) = 0;
          }
        }
      }
    }
    iVar7 = iVar7 + 1;
    iVar4 = iVar4 + 0xc;
  } while (iVar7 != 8);
  if (bVar5 < 8) {
    FUN_0e07e960(DAT_0e06bf84,param_2,0x20,0,0,0);
    return;
  }
  FUN_0e085d48(DAT_0e06bf84);
  return;
}

