
undefined1 * FUN_0e07f8d4(int param_1,byte *param_2,uint *param_3)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;
  undefined1 *puVar5;
  code *pcVar6;
  uint uVar7;
  byte *pbVar8;
  uint uVar9;
  undefined1 *puVar10;
  uint *puVar11;
  uint uVar12;
  uint uVar13;
  uint uVar14;
  undefined1 *puVar15;
  uint uVar16;
  uint uVar17;
  bool bVar18;
  uint local_54;
  byte *local_4c;
  undefined4 local_44;
  undefined1 local_40 [28];
  
  pcVar6 = *(code **)(param_1 + 4);
  if ((int)((uint)*(byte *)(param_1 + 2) << 0x1e) < 0) {
    puVar10 = (undefined1 *)0x0;
    while (uVar13 = (uint)*param_2, uVar13 != 0) {
      if (uVar13 != 0x25) {
        local_4c = param_2 + 1;
LAB_0e07f8fc:
        puVar10 = puVar10 + 1;
LAB_0e07f8fe:
        iVar1 = (*pcVar6)(uVar13,param_1);
        if (iVar1 < 0) goto LAB_0e07faf8;
        goto LAB_0e07f90c;
      }
      uVar13 = (uint)param_2[1];
      local_4c = param_2 + 2;
      if (uVar13 == 0x25) goto LAB_0e07f8fc;
      uVar14 = 0;
      uVar16 = 0;
      uVar9 = 0;
      do {
        puVar11 = param_3;
        uVar7 = uVar9;
        if (uVar16 < 0x20) {
          switch(uVar13) {
          default:
            if (9 < uVar13 - 0x30) goto LAB_0e07f94c;
LAB_0e07f9b4:
            uVar16 = uVar16 | 0x20;
            uVar7 = uVar9 * 10 + (uVar13 - 0x30);
            break;
          case 0x23:
            uVar16 = uVar16 | 0x10;
            break;
          case 0x27:
            break;
          case 0x2b:
            uVar16 = uVar16 | 2;
          case 0x20:
            uVar16 = uVar16 | 4;
            break;
          case 0x2d:
            uVar16 = uVar16 | 8;
            break;
          case 0x30:
            uVar16 = uVar16 | 1;
          }
        }
        else if (uVar16 < 0x80) {
          if (uVar13 - 0x30 < 10) {
            if ((uVar16 & 0x40) == 0) goto LAB_0e07f9b4;
            uVar14 = uVar14 * 10 + (uVar13 - 0x30);
          }
          else {
LAB_0e07f94c:
            if (uVar13 == 0x2a) {
              puVar11 = param_3 + 1;
              uVar7 = *param_3;
              if ((uVar16 & 0x40) == 0) {
                if ((int)uVar7 < 0) {
                  uVar7 = -uVar7;
                  uVar16 = uVar16 | 0x28;
                }
                else {
                  uVar16 = uVar16 | 0x20;
                }
              }
              else {
                uVar14 = uVar7;
                uVar7 = uVar9;
              }
            }
            else {
              if (uVar13 != 0x2e) goto LAB_0e07f9d2;
              if ((uVar16 & 0x40) != 0) {
                return puVar10;
              }
              uVar16 = uVar16 | 0x40;
            }
          }
        }
        else {
LAB_0e07f9d2:
          if (uVar13 == 0x6c) {
            if ((uVar16 & 0x80) != 0) {
              uVar16 = uVar16 | 0x200;
            }
            uVar16 = uVar16 | 0x80;
          }
          else {
            if (0x6c < uVar13) {
              if ((uVar13 == 0x74) || (uVar13 == 0x7a)) goto switchD_0e07f92e_caseD_27;
              break;
            }
            if (uVar13 == 0x68) {
              if ((uVar16 & 0x100) != 0) {
                uVar16 = uVar16 | 0x200;
              }
              uVar16 = uVar16 | 0x100;
            }
            else {
              if ((uVar13 != 0x6a) && (uVar13 != 0x4c)) break;
              uVar16 = uVar16 | 0x280;
            }
          }
        }
switchD_0e07f92e_caseD_27:
        pbVar8 = local_4c + 1;
        uVar13 = (uint)*local_4c;
        param_3 = puVar11;
        uVar9 = uVar7;
        local_4c = pbVar8;
      } while (uVar13 != 0);
      uVar9 = uVar13 | 0x20;
      if ((int)uVar14 < 0) {
        uVar16 = uVar16 & 0xffffffbf;
        uVar14 = 0;
      }
      if ((uVar9 - 0x65 < 3) || (uVar9 == 0x61)) {
        uVar13 = 7;
        param_3 = (uint *)(((int)puVar11 + 7U & 0xfffffff8) + 8);
        puVar15 = DAT_0e07fcb8;
        goto LAB_0e07fa12;
      }
      uVar17 = uVar14;
      local_54 = uVar14;
      switch(uVar13) {
      case 99:
        param_3 = puVar11 + 1;
        uVar13 = 1;
        puVar15 = local_40;
        local_40[0] = (char)*puVar11;
        goto LAB_0e07fa12;
      case 100:
      case 0x69:
        if ((uVar16 & 0x80) == 0) {
          param_3 = puVar11 + 1;
          uVar2 = *puVar11;
          if ((uVar16 & 0x100) == 0) goto LAB_0e07fb7c;
          if ((uVar16 & 0x200) == 0) {
            iVar1 = uVar2 << 0x10;
            uVar2 = (int)(short)uVar2;
          }
          else {
            iVar1 = uVar2 << 0x18;
            uVar2 = (int)(char)uVar2;
          }
          uVar4 = iVar1 >> 0x1f;
        }
        else if ((uVar16 & 0x200) == 0) {
          uVar2 = *puVar11;
LAB_0e07fb7c:
          param_3 = puVar11 + 1;
          uVar4 = (int)uVar2 >> 0x1f;
        }
        else {
          puVar11 = (uint *)((int)puVar11 + 7U & 0xfffffff8);
          uVar4 = puVar11[1];
          param_3 = puVar11 + 2;
          uVar2 = *puVar11;
        }
        uVar12 = uVar16 & 0xffffffef;
        if ((int)uVar4 < 0) {
          bVar18 = uVar2 != 0;
          uVar2 = -uVar2;
          uVar12 = uVar12 | 0x400;
          uVar4 = -uVar4 - (uint)bVar18;
LAB_0e07fb3e:
          uVar9 = 10;
          goto LAB_0e07fb44;
        }
        if (((uVar2 != 0 || uVar4 != 0) || ((uVar16 & 0x40) == 0)) || (uVar14 != 0))
        goto LAB_0e07fb3e;
        uVar16 = uVar16 & 0xffffffee;
        goto LAB_0e07fbbe;
      default:
        if (uVar9 == 0x78) {
          uVar9 = 0x78 - uVar13 | 0x10;
          break;
        }
        iVar1 = (*pcVar6)(0x25,param_1);
        if (-1 < iVar1) {
          puVar10 = puVar10 + 2;
          param_3 = puVar11;
          goto LAB_0e07f8fe;
        }
        goto LAB_0e07faf8;
      case 0x6f:
        uVar9 = 8;
        uVar13 = 0;
        break;
      case 0x70:
        uVar16 = uVar16 | 0x10;
        uVar9 = 0x10;
        uVar13 = 0x78;
        break;
      case 0x73:
        param_3 = puVar11 + 1;
        puVar15 = (undefined1 *)*puVar11;
        if ((undefined1 *)*puVar11 == (undefined1 *)0x0) {
          puVar15 = DAT_0e07fcbc;
        }
        if ((uVar16 & 0x40) == 0) {
          uVar14 = 0xffffffff;
        }
        uVar13 = FUN_0e08867a(puVar15,uVar14);
LAB_0e07fa12:
        uVar14 = uVar7;
        if ((uVar16 & 8) == 0) {
          for (; uVar13 < uVar14; uVar14 = uVar14 - 1) {
            iVar1 = (*pcVar6)(0x20,param_1);
            if (iVar1 < 0) goto LAB_0e07faf8;
          }
          puVar10 = puVar10 + (uVar7 - uVar14);
        }
        puVar5 = puVar15;
        while (puVar5 != puVar15 + uVar13) {
          iVar1 = (*pcVar6)(*puVar5,param_1);
          puVar5 = puVar5 + 1;
          if (iVar1 < 0) goto LAB_0e07faf8;
        }
        iVar1 = uVar14 - uVar13;
        puVar5 = puVar5 + ((int)puVar10 - (int)puVar15);
        goto LAB_0e07fd10;
      case 0x75:
        uVar16 = uVar16 & 0xffffffef;
        uVar9 = 10;
      }
      if ((uVar16 & 0x80) == 0) {
        param_3 = puVar11 + 1;
        uVar2 = *puVar11;
        uVar4 = 0;
        if ((uVar16 & 0x100) != 0) {
          if ((uVar16 & 0x200) == 0) {
            uVar2 = uVar2 & 0xffff;
          }
          else {
            uVar2 = uVar2 & 0xff;
          }
          uVar4 = 0;
        }
      }
      else if ((uVar16 & 0x200) == 0) {
        param_3 = puVar11 + 1;
        uVar2 = *puVar11;
        uVar4 = 0;
      }
      else {
        puVar11 = (uint *)((int)puVar11 + 7U & 0xfffffff8);
        uVar4 = puVar11[1];
        param_3 = puVar11 + 2;
        uVar2 = *puVar11;
      }
      if (uVar2 == 0 && uVar4 == 0) {
        uVar12 = uVar16 & 0xffffffe9;
        if (((uVar16 & 0x40) == 0) || (uVar14 != 0)) goto LAB_0e07fb44;
        uVar16 = uVar16 & 0xffffffe8;
LAB_0e07fc1a:
        uVar12 = uVar16 & 0x10;
        if (uVar12 == 0) {
          uVar17 = local_54;
LAB_0e07fbbe:
          if ((uVar16 & 0x406) != 0) {
            uVar17 = uVar17 + 1;
          }
          uVar12 = 0;
        }
        else {
          uVar17 = local_54;
          if (uVar13 != 0) goto LAB_0e07fcac;
          uVar17 = local_54 + 1;
        }
      }
      else {
        uVar12 = uVar16 & 0xfffffff9;
LAB_0e07fb44:
        iVar1 = FUN_0e088692(uVar2,uVar4,local_40,uVar9);
        local_54 = iVar1 - (int)local_40;
        uVar16 = uVar12;
        if ((-1 < (int)(uVar12 << 0x19)) ||
           (uVar16 = uVar12 & 0xfffffffe, (int)uVar14 <= (int)local_54)) goto LAB_0e07fc1a;
        if (uVar13 == 0) {
          uVar16 = uVar12 & 0xffffffee;
          goto LAB_0e07fbbe;
        }
        uVar12 = uVar12 & 0x10;
        if (uVar12 == 0) {
          goto LAB_0e07fbbe;
        }
LAB_0e07fcac:
        uVar17 = uVar17 + 2;
      }
      if (-1 < (int)(uVar16 << 0x1c)) {
        uVar9 = uVar17;
        if ((int)(uVar16 << 0x1f) < 0) {
          if ((int)uVar17 < (int)uVar7) {
            uVar14 = (uVar7 - uVar17) + local_54;
            uVar9 = uVar7;
          }
          else {
            uVar14 = local_54;
          }
        }
        for (uVar17 = uVar9; (int)uVar17 < (int)uVar7; uVar17 = uVar17 + 1) {
          local_44 = uVar12;
          iVar1 = (*pcVar6)(0x20,param_1);
          if (iVar1 < 0) goto LAB_0e07faf8;
          uVar12 = local_44;
        }
        puVar10 = puVar10 + (uVar17 - uVar9);
      }
      if (uVar12 == 0) {
        puVar15 = puVar10;
        if ((uVar16 & 0x406) != 0) {
          puVar10 = puVar10 + 1;
          if ((uVar16 & 2) == 0) {
            uVar13 = 0x20;
          }
          else {
            uVar13 = 0x2b;
          }
          if ((uVar16 & 0x400) != 0) {
            uVar13 = 0x2d;
          }
LAB_0e07fd20:
          iVar1 = (*pcVar6)(uVar13,param_1);
          puVar15 = puVar10;
          goto joined_r0x0e07fd26;
        }
      }
      else {
        iVar1 = (*pcVar6)(0x30,param_1);
        if (iVar1 < 0) {
LAB_0e07faf8:
          *(byte *)(param_1 + 2) = *(byte *)(param_1 + 2) | 4;
          goto LAB_0e07fb04;
        }
        if (uVar13 != 0) {
          puVar10 = puVar10 + 2;
          goto LAB_0e07fd20;
        }
        puVar10 = puVar10 + 1;
        puVar15 = puVar10;
      }
      while ((int)local_54 < (int)(puVar15 + (uVar14 - (int)puVar10))) {
        puVar10 = puVar10 + 1;
        iVar1 = (*pcVar6)(0x30,param_1);
joined_r0x0e07fd26:
        if (iVar1 < 0) goto LAB_0e07faf8;
      }
      uVar13 = local_54;
      while (uVar13 != 0) {
        iVar1 = (*pcVar6)(local_40[uVar13 - 1],param_1);
        uVar13 = uVar13 - 1;
        if (iVar1 < 0) goto LAB_0e07faf8;
      }
      iVar1 = uVar7 - uVar17;
      puVar5 = puVar10 + local_54;
LAB_0e07fd10:
      puVar10 = puVar5;
      while (0 < (int)(puVar5 + (iVar1 - (int)puVar10))) {
        puVar10 = puVar10 + 1;
        iVar3 = (*pcVar6)(0x20,param_1);
        if (iVar3 < 0) goto LAB_0e07faf8;
      }
LAB_0e07f90c:
      param_2 = local_4c;
    }
  }
  else {
LAB_0e07fb04:
    puVar10 = (undefined1 *)0xffffffff;
  }
  return puVar10;
}

