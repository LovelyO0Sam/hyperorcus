
char FUN_0e0b2b78(void)

{
  byte bVar1;
  char cVar2;
  
  bVar1 = *DAT_0e0b2bc4;
  if (bVar1 < 9) {
    cVar2 = '\0';
    if (bVar1 != 0) {
      switch(bVar1) {
      case 1:
        return '\b';
      case 2:
        return '\x10';
      default:
        return '\0';
      case 4:
        return ' ';
      case 8:
        return '@';
      }
    }
  }
  else {
    if (bVar1 == 0x20) {
      return '\x04';
    }
    if (bVar1 != 0x40) {
      return (bVar1 == 0x10) * '\b';
    }
    cVar2 = '\x02';
  }
  return cVar2;
}

