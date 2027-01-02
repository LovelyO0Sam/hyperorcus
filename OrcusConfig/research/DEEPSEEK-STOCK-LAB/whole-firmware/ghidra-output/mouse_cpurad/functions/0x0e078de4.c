
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_0e078de4(undefined4 param_1,int *param_2,undefined4 param_3,undefined4 param_4)

{
  byte bVar1;
  undefined4 *puVar2;
  uint uVar3;
  undefined4 uVar4;
  int iVar5;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  undefined4 extraout_r1_01;
  int iVar6;
  int *piVar7;
  int iVar8;
  uint uVar9;
  uint uVar10;
  uint uVar11;
  int iVar12;
  undefined8 uVar13;
  undefined4 uStack_20;
  undefined4 uStack_1c;
  
  uStack_20 = param_3;
  uStack_1c = param_4;
  FUN_0e07d7b8(DAT_0e078fe0,param_2,0xffffffff,0xffffffff,param_1,param_2);
  uVar11 = param_2[1];
  if (uVar11 - 1 < 0xff) {
    uVar10 = 0;
    uVar9 = 0;
    do {
      if ((int)((uVar11 >> (uVar10 & 0xff)) << 0x1f) < 0) {
        uVar3 = FUN_0e07b92c();
        if (-1 < (int)((uVar3 >> (uVar10 & 0xff)) << 0x1f)) goto switchD_0e078e8e_default;
        uVar9 = uVar9 + 1 & 0xff;
      }
      uVar10 = uVar10 + 1;
    } while (uVar10 != 8);
    if (uVar9 != 0) {
      switch((char)param_2[4]) {
      case '\b':
        uVar4 = 0;
        break;
      default:
        goto switchD_0e078e8e_default;
      case '\n':
        uVar4 = 1;
        break;
      case '\f':
        uVar4 = 2;
        break;
      case '\x0e':
        uVar4 = 3;
      }
      bVar1 = *(byte *)((int)param_2 + 0x11);
      if (uVar9 == 1) {
        switch(bVar1) {
        case 0:
        case 1:
        case 2:
        case 3:
        case 4:
        case 5:
        case 6:
        case 7:
        case 8:
          piVar7 = (int *)*param_2;
          if ((piVar7 == (int *)0x0) || (0x7f < *piVar7 - 1U)) goto LAB_0e078e6c;
          uStack_20 = CONCAT22((short)*piVar7 * 0x10 + -1,(ushort)bVar1);
          *(undefined1 *)(DAT_0e078fe4 + 0x26) = 1;
          uStack_1c = CONCAT31(uStack_1c._1_3_,1);
          iVar12 = FUN_0e07b998(uVar11,uVar4,&uStack_20,DAT_0e078fe8);
          goto LAB_0e078ed4;
        }
      }
      else if (bVar1 == 0) {
LAB_0e078e6c:
        *(undefined1 *)(DAT_0e078fe4 + 0x26) = 0;
        iVar12 = FUN_0e07b938(uVar11,uVar4,bVar1,DAT_0e078fe8);
LAB_0e078ed4:
        puVar2 = DAT_0e078fe4;
        if (iVar12 == _DAT_0e078fec) {
          uVar11 = uVar9 * 2;
          if (*param_2 == 0) {
            uVar10 = uVar11;
          }
          else {
            uVar10 = *(ushort *)(*param_2 + 0xc) * uVar11 + uVar11;
          }
          if ((uint)param_2[3] < uVar10) {
            iVar12 = -0xc;
            goto LAB_0e078e04;
          }
          *(char *)((int)DAT_0e078fe4 + 0x51) = (char)uVar9;
          iVar12 = param_2[2];
          puVar2[0x16] = iVar12;
          if (*(char *)(puVar2 + 0x26) != '\0') {
            uVar11 = (*(ushort *)(*param_2 + 0xc) * uVar9 + uVar9) * 2;
          }
          iVar12 = FUN_0e081534(puVar2[0x15],iVar12,uVar11,&uStack_20);
          if (iVar12 != 0) goto LAB_0e078e04;
          if (*(char *)(puVar2 + 0x26) != '\0') {
            uVar9 = (uint)(ushort)((*(short *)(*param_2 + 0xc) + 1) * (short)uVar9);
          }
          iVar12 = FUN_0e07ba4c(uStack_20,uVar9);
          piVar7 = _DAT_0e078ff0;
          if (iVar12 != _DAT_0e078fec) goto switchD_0e078e8e_default;
          iVar5 = param_2[1];
          iVar6 = param_2[2];
          iVar8 = param_2[3];
          *_DAT_0e078ff0 = *param_2;
          piVar7[1] = iVar5;
          piVar7[2] = iVar6;
          piVar7[3] = iVar8;
          piVar7[4] = param_2[4];
          puVar2[9] = 0;
          param_2 = (int *)*param_2;
          if (param_2 == (int *)0x0) {
LAB_0e078fd4:
            FUN_0e078bdc();
            uVar4 = extraout_r1_01;
          }
          else {
            iVar5 = param_2[1];
            iVar6 = param_2[2];
            iVar8 = param_2[3];
            piVar7[5] = *param_2;
            piVar7[6] = iVar5;
            piVar7[7] = iVar6;
            piVar7[8] = iVar8;
            puVar2[10] = piVar7 + 5;
            *(undefined2 *)(puVar2 + 0x13) = 0;
            if (puVar2[0xf] == 0) goto LAB_0e078fd4;
            *puVar2 = 0;
            if (*(char *)(puVar2 + 0x26) == '\0') {
              FUN_0e07e960(piVar7 + 0xe,iVar5,0,0,
                           puVar2[0xf] + 0x1f >> 5 |
                           (uint)(0xffffffe0 < (uint)puVar2[0xf]) * 0x8000000,0);
              uVar4 = extraout_r1;
            }
            else {
              uVar13 = FUN_0e07badc();
              uVar4 = (undefined4)((ulonglong)uVar13 >> 0x20);
              if ((int)uVar13 != iVar12) {
                puVar2[9] = 0xfffffffb;
                thunk_FUN_0e07d750(piVar7 + -5);
                uVar4 = extraout_r1_00;
              }
            }
          }
          iVar12 = FUN_0e07d7b8(_DAT_0e078ff4,uVar4,0xffffffff,0xffffffff);
          if (iVar12 != 0) {
            puVar2[9] = iVar12;
          }
          iVar12 = puVar2[9];
          goto LAB_0e078e04;
        }
      }
    }
  }
switchD_0e078e8e_default:
  iVar12 = -0x16;
LAB_0e078e04:
  thunk_FUN_0e07d750(DAT_0e078fe0);
  return iVar12;
}

